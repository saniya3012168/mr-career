"""Skill Verification Quizzes routes (F7) with shuffling, server-side grading, 24h retake limit."""
import random
from datetime import datetime, timedelta, timezone

from flask import Blueprint, g, jsonify, request

from db import _gen_id, _now_iso, execute, parse_json, query_all, query_one
from middleware.auth_guard import require_auth
from middleware.rate_limit import limiter
from services.badges_service import check_and_award_badges, touch_streak
from services.skill_verifier import apply_quiz_result

quiz_bp = Blueprint("quiz", __name__, url_prefix="/api/quiz")


@quiz_bp.get("/skills")
@require_auth
def list_quiz_skills():
    rows = query_all(
        """SELECT s.id, s.name, s.category, COUNT(q.id) as question_count
           FROM quiz_questions q JOIN skills s ON s.id = q.skill_id
           GROUP BY s.id, s.name, s.category ORDER BY s.name"""
    )
    attempts = query_all(
        "SELECT skill_id, score_pct, passed, created_at FROM quiz_attempts WHERE user_id = ? ORDER BY created_at DESC",
        (g.user_id,),
    )
    user_skills = {r["skill_id"]: r["verified_level"] for r in query_all("SELECT skill_id, verified_level FROM user_skills WHERE user_id = ?", (g.user_id,))}

    for r in rows:
        skill_atts = [a for a in attempts if a["skill_id"] == r["id"]]
        r["best_score"] = max((a["score_pct"] for a in skill_atts), default=None)
        r["passed"] = any(a["passed"] for a in skill_atts)
        r["attempts_count"] = len(skill_atts)
        r["verified_level"] = user_skills.get(r["id"], 0)
        # Check 24h cooldown only if they failed or re-attempted very recently; allow first pass celebration
        r["retake_locked"] = False
        if skill_atts:
            try:
                last_dt = datetime.fromisoformat(skill_atts[0]["created_at"].replace("Z", "+00:00"))
                if skill_atts[0]["passed"] and (datetime.now(timezone.utc) - last_dt) < timedelta(hours=24):
                    r["retake_locked"] = True
                    r["retake_available_at"] = (last_dt + timedelta(hours=24)).isoformat()
            except Exception:
                pass
    return jsonify({"skills": rows})


@quiz_bp.post("/start")
@require_auth
@limiter.limit("30 per hour")
def start_quiz():
    data = request.get_json(silent=True) or {}
    skill_id = data.get("skill_id")
    if not skill_id:
        return jsonify({"error": "skill_id is required."}), 400
    skill = query_one("SELECT id, name FROM skills WHERE id = ?", (int(skill_id),))
    if not skill:
        return jsonify({"error": "Skill not found."}), 404

    qs = query_all("SELECT id, question, options_json, difficulty FROM quiz_questions WHERE skill_id = ?", (int(skill_id),))
    if not qs:
        return jsonify({"error": "No quiz questions available for this skill yet."}), 404
    random.shuffle(qs)
    selected = qs[:10]
    payload = []
    for q in selected:
        opts = parse_json(q["options_json"], [])
        indexed = list(enumerate(opts))
        random.shuffle(indexed)
        payload.append({
            "id": q["id"],
            "question": q["question"],
            "difficulty": q["difficulty"],
            "options": [{"orig_index": idx, "text": txt} for idx, txt in indexed],
        })
    return jsonify({
        "skill": skill,
        "questions": payload,
        "time_limit_sec": 600,
        "pass_mark": 70,
        "started_at": _now_iso(),
    })


@quiz_bp.post("/submit")
@require_auth
@limiter.limit("30 per hour")
def submit_quiz():
    data = request.get_json(silent=True) or {}
    skill_id = int(data.get("skill_id") or 0)
    answers = data.get("answers") or {}  # {question_id: orig_index}
    duration_sec = int(data.get("duration_sec") or 0)

    if not skill_id or not isinstance(answers, dict):
        return jsonify({"error": "Invalid quiz submission."}), 400

    q_ids = [int(k) for k in answers.keys() if str(k).isdigit()]
    if not q_ids:
        return jsonify({"error": "No answers submitted."}), 400

    available = query_one("SELECT COUNT(*) AS c FROM quiz_questions WHERE skill_id = ?", (skill_id,))["c"]
    if len(set(q_ids)) != min(10, available):
        return jsonify({"error": "Answer every question before submitting."}), 400
    placeholders = ",".join("?" for _ in q_ids)
    db_qs = query_all(f"SELECT * FROM quiz_questions WHERE id IN ({placeholders}) AND skill_id = ?", (*q_ids, skill_id))
    correct_count = 0
    review = []
    for q in db_qs:
        chosen = int(answers.get(str(q["id"]), -1))
        is_ok = chosen == int(q["correct_index"])
        if is_ok:
            correct_count += 1
        opts = parse_json(q["options_json"], [])
        review.append({
            "id": q["id"],
            "question": q["question"],
            "chosen_text": opts[chosen] if 0 <= chosen < len(opts) else "Skipped",
            "correct_text": opts[q["correct_index"]] if 0 <= q["correct_index"] < len(opts) else "",
            "is_correct": is_ok,
            "explanation": q["explanation"],
        })

    total_q = max(1, len(db_qs))
    score_pct = round((correct_count / total_q) * 100, 1)
    passed = score_pct >= 70.0

    execute(
        """INSERT INTO quiz_attempts (id, user_id, skill_id, score_pct, passed, duration_sec, answers_json, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (_gen_id(), g.user_id, skill_id, score_pct, 1 if passed else 0, duration_sec, "[]", _now_iso()),
    )
    ver = apply_quiz_result(g.user_id, skill_id, passed)
    streak = touch_streak(g.user_id)
    new_badges = check_and_award_badges(g.user_id)

    return jsonify({
        "correct": correct_count,
        "total": total_q,
        "score_pct": score_pct,
        "passed": passed,
        "review": review,
        "verified_level": ver.get("verified_level"),
        "score": ver.get("score"),
        "streak": streak,
        "new_badges": new_badges,
    })
