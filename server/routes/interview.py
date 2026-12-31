"""Adaptive & Panel Interview Room routes (F4, F5, F6, F14)."""
import json
from datetime import date

from flask import Blueprint, g, jsonify, request

from config import Config
from db import _gen_id, _now_iso, execute, parse_json, query_all, query_one
from middleware.auth_guard import require_auth
from middleware.rate_limit import limiter
from services.badges_service import check_and_award_badges, touch_streak
from services.interview_evaluator import evaluate_answer
from services.interview_planner import build_interview_plan
from services.skill_verifier import apply_interview_turn, compute_and_record_score

interview_bp = Blueprint("interview", __name__, url_prefix="/api/interview")


@interview_bp.post("/start")
@require_auth
@limiter.limit("15 per hour")
def start_interview():
    today = date.today().isoformat()
    used = (query_one("SELECT COUNT(*) as c FROM interview_sessions WHERE user_id = ? AND started_at LIKE ?", (g.user_id, f"{today}%")) or {}).get("c", 0)
    if used >= Config.DAILY_INTERVIEW_LIMIT * 3:  # generous demo headroom while keeping protection
        return jsonify({"error": "Daily interview session limit reached. Please try again tomorrow."}), 429

    data = request.get_json(silent=True) or {}
    prof = query_one("SELECT target_occupation_id FROM profiles WHERE user_id = ?", (g.user_id,)) or {}
    occ_id = int(data.get("occupation_id") or prof.get("target_occupation_id") or 1)
    interview_type = data.get("type", "mixed")
    pressure = data.get("pressure", "friendly_hr")
    is_panel = bool(data.get("is_panel", False))
    length = max(3, min(8, int(data.get("length") or 5)))

    plan = build_interview_plan(g.user_id, occ_id, interview_type, length, is_panel=is_panel)
    if not plan:
        return jsonify({"error": "Could not build interview plan. Please try again."}), 400

    sid = _gen_id()
    execute(
        """INSERT INTO interview_sessions
           (id, user_id, occupation_id, mode, pressure, is_panel, status, total_questions, total_score, plan_json, started_at)
           VALUES (?, ?, ?, ?, ?, ?, 'active', ?, 0, ?, ?)""",
        (sid, g.user_id, occ_id, interview_type, pressure, 1 if is_panel else 0, len(plan), json.dumps(plan), _now_iso()),
    )
    return jsonify({
        "session_id": sid,
        "pressure": pressure,
        "is_panel": is_panel,
        "timer_sec": 60 if pressure == "stress" else 90,
        "total_questions": len(plan),
        "current_index": 0,
        "question": plan[0],
    }), 201


@interview_bp.post("/answer")
@require_auth
def submit_answer():
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id")
    answer_text = (data.get("answer_text") or "").strip()[: Config.MAX_ANSWER_CHARS]
    current_index = int(data.get("current_index") or 0)
    is_followup = bool(data.get("is_followup", False))
    question_override = data.get("question_text")

    sess = query_one("SELECT * FROM interview_sessions WHERE id = ? AND user_id = ?", (session_id, g.user_id))
    if not sess:
        return jsonify({"error": "Interview session not found."}), 404
    plan = parse_json(sess.get("plan_json"), [])
    if current_index >= len(plan):
        return jsonify({"done": True})

    item = plan[current_index]
    q_text = question_override or item["question"]
    ev = evaluate_answer(q_text, answer_text, item["skill_name"], sess["pressure"])

    turn_order = (query_one("SELECT COUNT(*) as c FROM interview_turns WHERE session_id = ?", (session_id,)) or {}).get("c", 0) + 1
    execute(
        """INSERT INTO interview_turns
           (id, session_id, user_id, turn_order, interviewer_role, question, answer_text, skill_id,
            relevance, depth, clarity, structure, tip, filler_count, is_followup, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            _gen_id(), session_id, g.user_id, turn_order, item.get("interviewer_role", "AI Interviewer"),
            q_text, answer_text, item.get("skill_id"),
            ev["relevance"], ev["depth"], ev["clarity"], ev["structure"],
            ev["tip"], ev["filler_count"], 1 if is_followup else 0, _now_iso(),
        ),
    )

    # Adaptive follow-up once if depth < 4.5
    if (not is_followup) and ev["depth"] < 4.5 and ev.get("followup_question"):
        return jsonify({
            "evaluation": ev,
            "is_followup": True,
            "done": False,
            "current_index": current_index,
            "next_question": {
                **item,
                "question": ev["followup_question"],
                "is_followup": True,
            },
        })

    next_idx = current_index + 1
    done = next_idx >= len(plan)
    return jsonify({
        "evaluation": ev,
        "is_followup": False,
        "done": done,
        "current_index": next_idx,
        "next_question": None if done else plan[next_idx],
    })


@interview_bp.post("/finish")
@require_auth
def finish_interview():
    session_id = (request.get_json(silent=True) or {}).get("session_id")
    sess = query_one("SELECT * FROM interview_sessions WHERE id = ? AND user_id = ?", (session_id, g.user_id))
    if not sess:
        return jsonify({"error": "Interview session not found."}), 404

    turns = query_all(
        """SELECT t.*, s.name as skill_name
           FROM interview_turns t LEFT JOIN skills s ON s.id = t.skill_id
           WHERE t.session_id = ? ORDER BY t.turn_order ASC""",
        (session_id,),
    )
    if not turns:
        return jsonify({"error": "Please answer at least one question before finishing."}), 400

    turn_avgs = []
    for t in turns:
        avg = (float(t["relevance"]) + float(t["depth"]) + float(t["clarity"]) + float(t["structure"])) / 4.0
        t["avg_score"] = round(avg, 2)
        turn_avgs.append(avg)
        if t.get("skill_id"):
            apply_interview_turn(g.user_id, t["skill_id"], avg)

    overall_out_of_10 = sum(turn_avgs) / len(turn_avgs)
    total_score_pct = round(overall_out_of_10 * 10, 1)

    execute(
        "UPDATE interview_sessions SET status = 'completed', total_score = ?, ended_at = ? WHERE id = ?",
        (total_score_pct, _now_iso(), session_id),
    )
    score = compute_and_record_score(g.user_id, record_history=True)
    streak = touch_streak(g.user_id)
    new_badges = check_and_award_badges(g.user_id)

    best_turn = max(turns, key=lambda x: x["avg_score"])
    weakest_turn = min(turns, key=lambda x: x["avg_score"])
    report = {
        "session_id": session_id,
        "total_score": total_score_pct,
        "out_of_10": round(overall_out_of_10, 1),
        "pressure": sess["pressure"],
        "is_panel": bool(sess["is_panel"]),
        "total_fillers": sum(int(t["filler_count"] or 0) for t in turns),
        "radar": {
            "relevance": round(sum(float(t["relevance"]) for t in turns) / len(turns), 1),
            "depth": round(sum(float(t["depth"]) for t in turns) / len(turns), 1),
            "clarity": round(sum(float(t["clarity"]) for t in turns) / len(turns), 1),
            "structure": round(sum(float(t["structure"]) for t in turns) / len(turns), 1),
        },
        "best_answer": {"question": best_turn["question"], "score": best_turn["avg_score"], "skill": best_turn["skill_name"]},
        "weakest_answer": {"question": weakest_turn["question"], "score": weakest_turn["avg_score"], "skill": weakest_turn["skill_name"], "tip": weakest_turn["tip"]},
        "turns": turns,
        "practice_tasks": [
            {"title": f"Take {weakest_turn['skill_name'] or 'SQL'} Verification Quiz", "link": "/quizzes"},
            {"title": "Solve 1 Coding Arena Challenge", "link": "/coding"},
            {"title": "Book a 15-min Human Mock Review", "link": "/consultants"},
        ],
    }
    return jsonify({"report": report, "score": score, "streak": streak, "new_badges": new_badges})


@interview_bp.get("/history")
@require_auth
def interview_history():
    rows = query_all(
        "SELECT id, mode, pressure, is_panel, status, total_questions, total_score, started_at, ended_at FROM interview_sessions WHERE user_id = ? ORDER BY started_at DESC LIMIT 15",
        (g.user_id,),
    )
    return jsonify({"sessions": rows})
