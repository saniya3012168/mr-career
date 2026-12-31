"""Set-difference Skill Gap Analyzer returning matched, weak, and missing skills."""


def analyze_gap(user_skills: list[dict], required_skills: list[dict]) -> dict:
    user_map = {us["skill_id"]: us for us in user_skills}
    matched, weak, missing = [], [], []

    for req in sorted(required_skills, key=lambda r: -float(r.get("weight", 1.0))):
        sid = req["skill_id"]
        req_lvl = int(req.get("required_level", 3))
        if sid not in user_map:
            missing.append({
                "skill_id": sid,
                "name": req["name"],
                "category": req.get("category", "General"),
                "required_level": req_lvl,
                "weight": req.get("weight", 1.0),
                "user_level": 0,
                "verified_level": 0,
            })
        else:
            us = user_map[sid]
            u_lvl = int(us.get("level", 2))
            entry = {
                "skill_id": sid,
                "name": req["name"],
                "category": req.get("category", "General"),
                "required_level": req_lvl,
                "weight": req.get("weight", 1.0),
                "user_level": u_lvl,
                "verified_level": int(us.get("verified_level", 0)),
            }
            if u_lvl < req_lvl:
                weak.append(entry)
            else:
                matched.append(entry)

    total = len(required_skills) or 1
    readiness_pct = round(((len(matched) + 0.5 * len(weak)) / total) * 100)
    return {
        "matched": matched,
        "weak": weak,
        "missing": missing,
        "readiness_pct": readiness_pct,
        "learning_order": [m["name"] for m in missing[:4]] + [w["name"] for w in weak[:3]],
    }
