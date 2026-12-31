"""Adaptive Interview Question Planner (60% skill gaps / 40% strengths, no recent repeats)."""
import random

from db import query_all


def build_interview_plan(user_id: str, occupation_id: int, interview_type: str = "mixed",
                         length: int = 5, is_panel: bool = False) -> list[dict]:
    user_skills = query_all("SELECT skill_id, level, verified_level FROM user_skills WHERE user_id = ?", (user_id,))
    user_map = {us["skill_id"]: us for us in user_skills}

    req_skills = query_all("SELECT skill_id, weight FROM occupation_skills WHERE occupation_id = ?", (occupation_id,)) if occupation_id else []
    gap_ids = [r["skill_id"] for r in req_skills if r["skill_id"] not in user_map]
    strength_ids = [r["skill_id"] for r in req_skills if r["skill_id"] in user_map] or [us["skill_id"] for us in user_skills]

    # Exclude questions asked in last 3 sessions
    recent = query_all(
        """SELECT t.question FROM interview_turns t
           JOIN interview_sessions s ON s.id = t.session_id
           WHERE s.user_id = ? ORDER BY t.created_at DESC LIMIT 20""",
        (user_id,),
    )
    used_qs = {r["question"] for r in recent}

    all_qs = query_all(
        """SELECT qb.id, qb.skill_id, qb.type, qb.difficulty, qb.question, s.name as skill_name
           FROM question_bank qb LEFT JOIN skills s ON s.id = qb.skill_id"""
    )
    if interview_type in ("hr", "tech"):
        filtered = [q for q in all_qs if q["type"] == interview_type]
        if len(filtered) >= length:
            all_qs = filtered

    def pick_from(pool, count, already):
        avail = [q for q in pool if q["question"] not in used_qs and q["id"] not in already]
        if len(avail) < count:
            avail = [q for q in pool if q["id"] not in already]
        random.shuffle(avail)
        return avail[:count]

    gap_target = max(1, round(length * 0.6))
    strength_target = max(0, length - gap_target)
    selected, chosen_ids = [], set()

    for q in pick_from([q for q in all_qs if q["skill_id"] in gap_ids], gap_target, chosen_ids):
        selected.append(q)
        chosen_ids.add(q["id"])
    for q in pick_from([q for q in all_qs if q["skill_id"] in strength_ids], strength_target, chosen_ids):
        selected.append(q)
        chosen_ids.add(q["id"])
    if len(selected) < length:
        for q in pick_from(all_qs, length - len(selected), chosen_ids):
            selected.append(q)
            chosen_ids.add(q["id"])

    panel_roles = [
        ("HR Partner", "Meera (HR)"),
        ("Tech Lead", "Rohan (Tech)"),
        ("Hiring Manager", "Priya (Manager)"),
    ]
    plan = []
    for idx, q in enumerate(selected[:length]):
        role_label = panel_roles[idx % 3][0] if is_panel else (
            "Friendly HR Coach" if interview_type == "hr" else "AI Technical Interviewer"
        )
        plan.append({
            "question_id": q["id"],
            "skill_id": q["skill_id"],
            "skill_name": q.get("skill_name") or "General",
            "type": q["type"],
            "difficulty": q["difficulty"],
            "question": q["question"],
            "interviewer_role": role_label,
        })
    return plan
