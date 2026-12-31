"""Core Career Intelligence routes: Score, Careers, Skill Gap, Jobs, Learning, AI Coach."""
from flask import Blueprint, g, jsonify, request

from config import Config
from db import execute, parse_json, query_all, query_one
from middleware.auth_guard import require_auth
from middleware.rate_limit import limiter
from services.coach import chat_with_coach, get_daily_count
from services.gap_analyzer import analyze_gap
from services.matcher import rank_items
from services.skill_verifier import compute_and_record_score

career_bp = Blueprint("career", __name__, url_prefix="/api")


def _get_user_skill_rows(user_id):
    return query_all(
        """SELECT us.skill_id, s.name, s.category, us.level, us.verified_level, us.last_used
           FROM user_skills us JOIN skills s ON s.id = us.skill_id
           WHERE us.user_id = ?""",
        (user_id,),
    )


def _get_occupations_with_skills():
    occs = query_all("SELECT * FROM occupations ORDER BY title")
    links = query_all(
        """SELECT os.occupation_id, os.skill_id, os.weight, os.required_level, s.name
           FROM occupation_skills os JOIN skills s ON s.id = os.skill_id"""
    )
    by_occ = {}
    for l in links:
        by_occ.setdefault(l["occupation_id"], []).append(l)
    for o in occs:
        rskills = by_occ.get(o["id"], [])
        o["required_skills"] = rskills
        o["required_skill_names"] = [r["name"] for r in rskills]
    return occs


@career_bp.get("/score")
@require_auth
def get_score():
    occ_id = request.args.get("occupation_id", type=int)
    score = compute_and_record_score(g.user_id, occupation_id=occ_id, record_history=False)
    history = query_all(
        "SELECT total, breakdown_json, created_at FROM score_history WHERE user_id = ? ORDER BY created_at ASC LIMIT 30",
        (g.user_id,),
    )
    for h in history:
        h["breakdown"] = parse_json(h.pop("breakdown_json", None), {})
    return jsonify({"score": score, "history": history})


@career_bp.post("/score")
@require_auth
def recompute_score():
    data = request.get_json(silent=True) or {}
    occ_id = data.get("occupation_id")
    if occ_id:
        execute("UPDATE profiles SET target_occupation_id = ? WHERE user_id = ?", (int(occ_id), g.user_id))
    score = compute_and_record_score(g.user_id, occupation_id=occ_id, record_history=True)
    return jsonify({"score": score})


@career_bp.get("/careers/recommend")
@require_auth
def recommend_careers():
    user_skills = _get_user_skill_rows(g.user_id)
    user_names = [u["name"] for u in user_skills]
    occs = _get_occupations_with_skills()
    ranked = rank_items(user_names, occs, skills_key="required_skill_names")
    prof = query_one("SELECT target_occupation_id FROM profiles WHERE user_id = ?", (g.user_id,)) or {}
    return jsonify({
        "careers": ranked[:12],
        "all_careers": [{"id": o["id"], "title": o["title"], "category": o["category"]} for o in occs],
        "target_occupation_id": prof.get("target_occupation_id"),
    })


@career_bp.post("/careers/select")
@require_auth
def select_career():
    occ_id = (request.get_json(silent=True) or {}).get("occupation_id")
    if not occ_id:
        return jsonify({"error": "occupation_id is required."}), 400
    execute("UPDATE profiles SET target_occupation_id = ? WHERE user_id = ?", (int(occ_id), g.user_id))
    score = compute_and_record_score(g.user_id, occupation_id=int(occ_id), record_history=True)
    return jsonify({"ok": True, "score": score})


@career_bp.get("/gap")
@career_bp.get("/gap/<int:occ_id>")
@require_auth
def skill_gap(occ_id=None):
    prof = query_one("SELECT target_occupation_id FROM profiles WHERE user_id = ?", (g.user_id,)) or {}
    target_id = occ_id or prof.get("target_occupation_id") or 1
    occ = query_one("SELECT * FROM occupations WHERE id = ?", (target_id,))
    if not occ:
        return jsonify({"error": "Occupation not found."}), 404
    user_skills = _get_user_skill_rows(g.user_id)
    req_skills = query_all(
        """SELECT os.skill_id, os.weight, os.required_level, s.name, s.category
           FROM occupation_skills os JOIN skills s ON s.id = os.skill_id
           WHERE os.occupation_id = ?""",
        (target_id,),
    )
    gap = analyze_gap(user_skills, req_skills)
    gap["occupation"] = occ
    return jsonify(gap)


@career_bp.get("/jobs/recommend")
@require_auth
def recommend_jobs():
    location = (request.args.get("location") or "").strip()
    experience = (request.args.get("experience") or "").strip()
    search = (request.args.get("q") or "").strip().lower()

    user_skills = _get_user_skill_rows(g.user_id)
    user_names = [u["name"] for u in user_skills]
    jobs = query_all("SELECT * FROM jobs ORDER BY id")
    links = query_all("SELECT js.job_id, s.name FROM job_skills js JOIN skills s ON s.id = js.skill_id")
    by_job = {}
    for l in links:
        by_job.setdefault(l["job_id"], []).append(l["name"])
    for j in jobs:
        j["required_skill_names"] = by_job.get(j["id"], [])

    ranked = rank_items(user_names, jobs, skills_key="required_skill_names")
    if location:
        ranked = [j for j in ranked if location.lower() in j["location"].lower()]
    if experience:
        ranked = [j for j in ranked if experience.lower() in j["experience_level"].lower()]
    if search:
        ranked = [j for j in ranked if search in j["title"].lower() or search in j["company"].lower()]

    locations = sorted({j["location"] for j in jobs})
    exps = sorted({j["experience_level"] for j in jobs})
    return jsonify({"jobs": ranked[:25], "locations": locations, "experience_levels": exps})


@career_bp.get("/learning")
@require_auth
def get_learning():
    skill_filter = request.args.get("skill", "").strip().lower()
    prof = query_one("SELECT target_occupation_id FROM profiles WHERE user_id = ?", (g.user_id,)) or {}
    occ_id = prof.get("target_occupation_id") or 1
    user_skills = _get_user_skill_rows(g.user_id)
    req_skills = query_all(
        "SELECT os.skill_id, os.weight, os.required_level, s.name, s.category FROM occupation_skills os JOIN skills s ON s.id = os.skill_id WHERE os.occupation_id = ?",
        (occ_id,),
    )
    gap = analyze_gap(user_skills, req_skills)
    priority_names = {s["name"] for s in gap["missing"] + gap["weak"]}

    rows = query_all(
        """SELECT lr.*, s.name as skill_name, s.category
           FROM learning_resources lr JOIN skills s ON s.id = lr.skill_id
           ORDER BY s.name"""
    )
    for r in rows:
        r["is_gap_priority"] = r["skill_name"] in priority_names
    if skill_filter:
        rows = [r for r in rows if skill_filter in r["skill_name"].lower() or skill_filter in r["title"].lower()]
    rows.sort(key=lambda r: (0 if r["is_gap_priority"] else 1, r["skill_name"]))
    return jsonify({"resources": rows[:60], "priority_skills": list(priority_names)[:10]})


@career_bp.get("/coach/history")
@require_auth
def coach_history():
    msgs = query_all("SELECT id, role, content, created_at FROM coach_messages WHERE user_id = ? ORDER BY created_at ASC LIMIT 50", (g.user_id,))
    used = get_daily_count(g.user_id)
    return jsonify({"messages": msgs, "remaining": max(0, Config.DAILY_COACH_LIMIT - used), "limit": Config.DAILY_COACH_LIMIT})


@career_bp.post("/coach/chat")
@require_auth
@limiter.limit("20 per hour")
def coach_chat():
    msg = ((request.get_json(silent=True) or {}).get("message") or "").strip()
    if not msg:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(msg) > 800:
        return jsonify({"error": "Please keep your message under 800 characters."}), 400
    return jsonify(chat_with_coach(g.user_id, msg))
