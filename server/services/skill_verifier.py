"""Skill verification state machine & Score History logger.

Verified level rules (NEVER decreases):
  0 = claimed only
  1 = quiz passed (70%+)
  2 = quiz + coding passed (or coding passed raises to at least 2)
  3 = interview answer rated 7+/10 raises verified level up to 3
"""
import json
from datetime import date

from db import _gen_id, _now_iso, execute, query_all, query_one
from services.scorer import score_profile


def compute_and_record_score(user_id: str, occupation_id=None, record_history: bool = True) -> dict:
    profile = query_one("SELECT * FROM profiles WHERE user_id = ?", (user_id,)) or {}
    occ_id = occupation_id or profile.get("target_occupation_id")
    if not occ_id:
        first_occ = query_one("SELECT id FROM occupations ORDER BY id LIMIT 1")
        occ_id = first_occ["id"] if first_occ else None

    user_skills = query_all(
        """SELECT us.*, s.name, s.category
           FROM user_skills us JOIN skills s ON s.id = us.skill_id
           WHERE us.user_id = ?""",
        (user_id,),
    )
    req_skills = (
        query_all(
            """SELECT os.skill_id, os.weight, os.required_level, s.name, s.category
               FROM occupation_skills os JOIN skills s ON s.id = os.skill_id
               WHERE os.occupation_id = ?""",
            (occ_id,),
        )
        if occ_id
        else []
    )
    recent_ivs = query_all(
        "SELECT total_score FROM interview_sessions WHERE user_id = ? AND status = 'completed' ORDER BY ended_at DESC LIMIT 3",
        (user_id,),
    )
    res = score_profile(profile, user_skills, req_skills, recent_ivs)
    occ_row = query_one("SELECT id, title FROM occupations WHERE id = ?", (occ_id,)) if occ_id else None
    res["occupation"] = occ_row

    if record_history:
        flat_bd = {k: v["score"] for k, v in res["breakdown"].items()}
        flat_bd["interview_locked"] = res["interview_locked"]
        execute(
            "INSERT INTO score_history (id, user_id, total, breakdown_json, created_at) VALUES (?, ?, ?, ?, ?)",
            (_gen_id(), user_id, res["total"], json.dumps(flat_bd), _now_iso()),
        )
    return res


def _raise_verified_level(user_id: str, skill_id: int, target_level: int):
    if not skill_id:
        return 0
    existing = query_one("SELECT id, verified_level FROM user_skills WHERE user_id = ? AND skill_id = ?", (user_id, skill_id))
    today = date.today().isoformat()
    if existing:
        new_lvl = max(int(existing["verified_level"] or 0), target_level)
        execute(
            "UPDATE user_skills SET verified_level = ?, last_used = ? WHERE id = ?",
            (new_lvl, today, existing["id"]),
        )
        return new_lvl
    else:
        execute(
            "INSERT INTO user_skills (id, user_id, skill_id, level, source, verified_level, last_used) VALUES (?, ?, ?, 3, 'verified', ?, ?)",
            (_gen_id(), user_id, skill_id, target_level, today),
        )
        return target_level


def apply_quiz_result(user_id: str, skill_id: int, passed: bool) -> dict:
    new_lvl = None
    if passed:
        new_lvl = _raise_verified_level(user_id, skill_id, 1)
    score = compute_and_record_score(user_id, record_history=True)
    return {"verified_level": new_lvl, "score": score}


def apply_code_result(user_id: str, skill_id: int, passed: bool) -> dict:
    new_lvl = None
    if passed and skill_id:
        new_lvl = _raise_verified_level(user_id, skill_id, 2)
    score = compute_and_record_score(user_id, record_history=True)
    return {"verified_level": new_lvl, "score": score}


def apply_interview_turn(user_id: str, skill_id: int, avg_score_out_of_10: float) -> int:
    if skill_id and avg_score_out_of_10 >= 7.0:
        return _raise_verified_level(user_id, skill_id, 3)
    return 0
