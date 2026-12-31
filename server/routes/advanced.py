"""Tier 3 Advanced Features: Heatmap (F10), Future Simulator (F11), Skill Decay & Market Pulse (F12),
Daily Challenge / Streaks / Badges / Leaderboard (F13), Day-in-the-Life Simulation (F15).
"""
import hashlib
import json
import os
from datetime import date, datetime

from flask import Blueprint, g, jsonify, request

from db import _now_iso, execute, parse_json, query_all, query_one
from middleware.auth_guard import require_auth
from services.badges_service import check_and_award_badges, touch_streak
from services.extractor import extract_skills
from services.gap_analyzer import analyze_gap
from services.matcher import rank_items
from services.skill_verifier import compute_and_record_score

advanced_bp = Blueprint("advanced", __name__, url_prefix="/api")
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


# ---------- F10: Resume vs Job Description Heatmap ----------
@advanced_bp.post("/heatmap")
@require_auth
def resume_jd_heatmap():
    data = request.get_json(silent=True) or {}
    jd_text = (data.get("job_description") or "").strip()
    if len(jd_text) < 20:
        return jsonify({"error": "Please paste a job description (at least 20 characters)."}), 400

    resume_row = query_one("SELECT raw_text FROM resumes WHERE user_id = ? ORDER BY uploaded_at DESC LIMIT 1", (g.user_id,))
    resume_text = (data.get("resume_text") or (resume_row or {}).get("raw_text") or "").strip()
    if not resume_text:
        return jsonify({"error": "Upload a resume first or paste your resume text to compare."}), 400

    master = query_all("SELECT id, name, category FROM skills")
    jd_skills = extract_skills(jd_text, master)
    res_skills = extract_skills(resume_text, master)
    res_map = {s["skill_id"]: s for s in res_skills}

    matched, missing = [], []
    for sk in jd_skills:
        if sk["skill_id"] in res_map:
            matched.append(sk["skill_name"])
        else:
            missing.append(sk["skill_name"])

    matched_l = {m.lower() for m in matched}
    missing_l = {m.lower() for m in missing}
    annotated_lines = []
    for line in resume_text.splitlines():
        if not line.strip():
            continue
        ll = line.lower()
        hits = [m for m in matched if m.lower() in ll]
        if hits:
            status = "green"
        elif any(w in ll for w in ["project", "built", "developed", "experience", "api", "data", "system"]):
            status = "amber"
        else:
            status = "neutral"
        annotated_lines.append({"text": line, "status": status, "matched_skills": hits})

    match_pct = round((len(matched) / len(jd_skills)) * 100) if jd_skills else 0
    return jsonify({
        "match_pct": match_pct,
        "jd_skill_count": len(jd_skills),
        "matched_skills": matched,
        "missing_skills": missing,
        "lines": annotated_lines,
    })


# ---------- F11: Career Future Simulator ----------
@advanced_bp.get("/simulator")
@require_auth
def future_simulator():
    prof = query_one("SELECT target_occupation_id FROM profiles WHERE user_id = ?", (g.user_id,)) or {}
    occ_id = request.args.get("occupation_id", type=int) or prof.get("target_occupation_id") or 1
    current_score = compute_and_record_score(g.user_id, occupation_id=occ_id, record_history=False)
    user_skills = query_all("SELECT us.*, s.name, s.category FROM user_skills us JOIN skills s ON s.id = us.skill_id WHERE us.user_id = ?", (g.user_id,))
    req_skills = query_all("SELECT os.skill_id, os.weight, os.required_level, s.name, s.category FROM occupation_skills os JOIN skills s ON s.id = os.skill_id WHERE os.occupation_id = ?", (occ_id,))
    gap = analyze_gap(user_skills, req_skills)

    jobs = query_all("SELECT id, title, company, location FROM jobs")
    jlinks = query_all("SELECT js.job_id, s.name FROM job_skills js JOIN skills s ON s.id = js.skill_id")
    by_job = {}
    for l in jlinks:
        by_job.setdefault(l["job_id"], []).append(l["name"])
    for j in jobs:
        j["required_skill_names"] = by_job.get(j["id"], [])

    base_names = [s["name"] for s in user_skills]
    gap_names = [m["name"] for m in gap["missing"]] + [w["name"] for w in gap["weak"]]
    req_count = max(1, len(req_skills))

    timeline = []
    running_score = float(current_score["total"])
    sim_skills = list(base_names)
    for month in range(0, 7):
        if month > 0 and (month - 1) < len(gap_names):
            closed = gap_names[month - 1]
            if closed not in sim_skills:
                sim_skills.append(closed)
            delta = round((300 / req_count) + (160 / req_count), 1)
            running_score = min(900, running_score + delta)
        else:
            closed = None
            if month > 0 and current_score["interview_locked"]:
                running_score = min(900, running_score + 45)
        ranked = rank_items(sim_skills, jobs, skills_key="required_skill_names")
        unlocked_jobs = sum(1 for r in ranked if r["match_pct"] >= 65)
        timeline.append({
            "month": f"M{month}" if month > 0 else "Now",
            "score": round(running_score),
            "skill_closed": closed or ("Mock Interview Unlocked" if month > 0 and current_score["interview_locked"] else "Baseline"),
            "unlocked_jobs": unlocked_jobs,
            "sample_jobs": [f"{r['title']} @ {r['company']}" for r in ranked[:2]],
        })

    return jsonify({
        "occupation": current_score.get("occupation"),
        "current_score": current_score["total"],
        "timeline": timeline,
    })


# ---------- F12: Skill Decay & Market Pulse ----------
@advanced_bp.get("/market-pulse")
@require_auth
def market_pulse():
    today = date.today()
    user_skills = query_all(
        """SELECT us.skill_id, s.name, s.category, us.level, us.verified_level, us.last_used
           FROM user_skills us JOIN skills s ON s.id = us.skill_id
           WHERE us.user_id = ?""",
        (g.user_id,),
    )
    trends = query_all("SELECT skill_id, month, job_count FROM skill_trends ORDER BY month ASC")
    by_sk = {}
    for t in trends:
        by_sk.setdefault(t["skill_id"], []).append(t)

    decay_items = []
    for us in user_skills:
        try:
            lu = date.fromisoformat(us["last_used"] or today.isoformat())
            months_since = max(0.0, (today - lu).days / 30.0)
        except Exception:
            months_since = 0.0
        freshness = max(0, min(100, round((1.0 - months_since / 24.0) * 100)))
        series = by_sk.get(us["skill_id"], [])
        if len(series) >= 2:
            old_c, new_c = series[0]["job_count"], series[-1]["job_count"]
            pct = round(((new_c - old_c) / max(1, old_c)) * 100)
        else:
            pct, new_c = 5, 100
        decay_items.append({
            **us,
            "months_since_used": round(months_since, 1),
            "freshness_pct": freshness,
            "demand_change_pct": pct,
            "trend": "up" if pct >= 8 else ("down" if pct <= -3 else "stable"),
            "current_demand": new_c,
        })

    # Top trending skills across market
    market_top = []
    for sid, series in by_sk.items():
        if len(series) >= 2:
            pct = round(((series[-1]["job_count"] - series[0]["job_count"]) / max(1, series[0]["job_count"])) * 100)
            market_top.append({"skill_id": sid, "growth_pct": pct, "job_count": series[-1]["job_count"]})
    sk_names = {r["id"]: r["name"] for r in query_all("SELECT id, name FROM skills")}
    for m in market_top:
        m["name"] = sk_names.get(m["skill_id"], "")
    market_top.sort(key=lambda x: (-x["growth_pct"], -x["job_count"]))

    return jsonify({"my_skills_pulse": decay_items, "trending_market": market_top[:12]})


# ---------- F13: Daily Challenge, Streaks, Badges & Leaderboard ----------
@advanced_bp.get("/challenge/daily")
@require_auth
def daily_challenge():
    today_s = date.today().isoformat()
    seed_int = int(hashlib.md5(today_s.encode()).hexdigest()[:8], 16)
    qs = query_all("SELECT q.id, q.question, q.options_json, q.explanation, s.name as skill_name FROM quiz_questions q JOIN skills s ON s.id = q.skill_id ORDER BY q.id")
    probs = query_all("SELECT id, title, difficulty FROM coding_problems ORDER BY id")
    mcq = qs[seed_int % len(qs)] if qs else None
    prob = probs[seed_int % len(probs)] if probs else None

    comp = query_one("SELECT * FROM daily_completions WHERE user_id = ? AND challenge_date = ?", (g.user_id, today_s)) or {"mcq_done": 0, "code_done": 0}
    streak = query_one("SELECT * FROM streaks WHERE user_id = ?", (g.user_id,)) or {"current_streak": 0, "best_streak": 0, "last_date": None}

    if mcq:
        mcq = {
            "id": mcq["id"],
            "skill_name": mcq["skill_name"],
            "question": mcq["question"],
            "options": parse_json(mcq["options_json"], []),
        }

    return jsonify({
        "date": today_s,
        "mcq": mcq,
        "problem": prob,
        "completed": {"mcq": bool(comp.get("mcq_done")), "code": bool(comp.get("code_done"))},
        "streak": streak,
    })


@advanced_bp.post("/challenge/complete-mcq")
@require_auth
def complete_daily_mcq():
    data = request.get_json(silent=True) or {}
    qid = int(data.get("question_id") or 0)
    chosen = int(data.get("chosen_index", -1))
    q = query_one("SELECT * FROM quiz_questions WHERE id = ?", (qid,))
    if not q:
        return jsonify({"error": "Question not found."}), 404
    ok = chosen == int(q["correct_index"])
    today_s = date.today().isoformat()
    exists = query_one("SELECT * FROM daily_completions WHERE user_id = ? AND challenge_date = ?", (g.user_id, today_s))
    if not exists:
        execute("INSERT INTO daily_completions (user_id, challenge_date, mcq_done, code_done, completed_at) VALUES (?, ?, ?, 0, ?)", (g.user_id, today_s, 1 if ok else 0, _now_iso()))
    elif ok:
        execute("UPDATE daily_completions SET mcq_done = 1 WHERE user_id = ? AND challenge_date = ?", (g.user_id, today_s))
    streak = touch_streak(g.user_id) if ok else (query_one("SELECT * FROM streaks WHERE user_id = ?", (g.user_id,)) or {"current_streak": 0, "best_streak": 0})
    badges = check_and_award_badges(g.user_id)
    return jsonify({"correct": ok, "explanation": q["explanation"], "correct_index": q["correct_index"], "streak": streak, "new_badges": badges})


@advanced_bp.get("/leaderboard")
@require_auth
def leaderboard():
    rows = query_all(
        """SELECT p.user_id, p.name, p.city,
                  (SELECT total FROM score_history sh WHERE sh.user_id = p.user_id ORDER BY sh.created_at DESC LIMIT 1) as score,
                  COALESCE((SELECT current_streak FROM streaks st WHERE st.user_id = p.user_id), 0) as streak,
                  (SELECT COUNT(*) FROM user_badges ub WHERE ub.user_id = p.user_id) as badges_count
           FROM profiles p
           WHERE p.role = 'student' AND p.opt_in_leaderboard = 1"""
    )
    out = []
    for r in rows:
        first_name = (r["name"] or "Student").split()[0]
        out.append({
            "display_name": first_name,
            "is_me": r["user_id"] == g.user_id,
            "city": r["city"],
            "score": round(float(r["score"] or 0)),
            "streak": int(r["streak"] or 0),
            "badges_count": int(r["badges_count"] or 0),
        })
    out.sort(key=lambda x: (-x["score"], -x["streak"]))
    badges_all = query_all(
        """SELECT b.id, b.code, b.name, b.description, b.icon, b.rule,
                  ub.earned_at
           FROM badges b LEFT JOIN user_badges ub ON ub.badge_id = b.id AND ub.user_id = ?
           ORDER BY b.id""",
        (g.user_id,),
    )
    return jsonify({"leaderboard": out[:20], "badges": badges_all})


# ---------- F15: Day-in-the-Life Task Simulations ----------
@advanced_bp.get("/simulations")
@require_auth
def list_simulations():
    with open(os.path.join(DATA_DIR, "simulations.json"), "r", encoding="utf-8") as f:
        sims = json.load(f)
    return jsonify({"simulations": sims})
