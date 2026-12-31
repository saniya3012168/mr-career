"""Mr.Career 2.0 Verified Skill Score (900 points) — pure reproducible formula.

Components (per MrCareer_2.0_Complete_Build_Plan.pdf Section 3):
  - Skill match (resume):        300 pts (matched required / total required * 300)
  - Verified skills (quiz+code): 250 pts (avg(verified_level/3) over required * 250)
  - Interview performance:       150 pts (avg last 3 interview scores [0..100] / 100 * 150)
  - Experience:                  100 pts (min(years / 5, 1) * 100)
  - Education:                    60 pts (PG=60, UG=45, Diploma=30)
  - Certifications & projects:    40 pts (min(count / 5, 1) * 40)
Total = 900 pts.
"""


def score_profile(profile: dict, user_skills: list[dict], required_skills: list[dict],
                  recent_interviews: list[dict]) -> dict:
    """Pure function returning total score (/900) and granular component breakdown."""
    req_ids = [r["skill_id"] for r in required_skills] if required_skills else []
    user_map = {us["skill_id"]: us for us in user_skills}

    # 1. Skill Match (300)
    if req_ids:
        matched = sum(1 for sid in req_ids if sid in user_map)
        match_ratio = matched / len(req_ids)
    else:
        matched = len(user_skills)
        match_ratio = min(len(user_skills) / 8.0, 1.0)
    skill_match_pts = round(match_ratio * 300, 1)

    # 2. Verified Skills (250)
    if req_ids:
        avg_ver = sum(min(max(user_map[sid].get("verified_level", 0), 0), 3) / 3.0 if sid in user_map else 0.0 for sid in req_ids) / len(req_ids)
    elif user_skills:
        avg_ver = sum(min(max(us.get("verified_level", 0), 0), 3) / 3.0 for us in user_skills) / len(user_skills)
    else:
        avg_ver = 0.0
    verified_pts = round(avg_ver * 250, 1)

    # 3. Interview Performance (150) — locked until at least 1 interview finished
    completed = [iv for iv in (recent_interviews or []) if iv.get("total_score") is not None][:3]
    interview_locked = len(completed) == 0
    if interview_locked:
        interview_pts = 0.0
    else:
        avg_iv = sum(float(iv["total_score"]) for iv in completed) / len(completed)
        # Normalize whether stored as 0..100 or 0..10
        norm = avg_iv / 100.0 if avg_iv > 10 else avg_iv / 10.0
        interview_pts = round(min(max(norm, 0.0), 1.0) * 150, 1)

    # 4. Experience (100)
    years = float(profile.get("experience_years") or 0)
    exp_pts = round(min(max(years / 5.0, 0.0), 1.0) * 100, 1)

    # 5. Education (60)
    edu = (profile.get("education") or "UG").upper()
    if "PG" in edu or "MASTER" in edu or "M.TECH" in edu or "MBA" in edu:
        edu_pts = 60.0
    elif "UG" in edu or "B.TECH" in edu or "B.E" in edu or "BACHELOR" in edu or "BSC" in edu:
        edu_pts = 45.0
    else:
        edu_pts = 30.0

    # 6. Certifications & Projects (40)
    certs = int(profile.get("certifications_count") or 0)
    cert_pts = round(min(max(certs / 5.0, 0.0), 1.0) * 40, 1)

    total = round(skill_match_pts + verified_pts + interview_pts + exp_pts + edu_pts + cert_pts)
    return {
        "total": min(total, 900),
        "max_score": 900,
        "interview_locked": interview_locked,
        "matched_count": matched,
        "required_count": len(req_ids),
        "breakdown": {
            "skill_match": {"score": skill_match_pts, "max": 300, "label": "Skill Match (Resume)", "note": f"{matched}/{len(req_ids) or 8} role skills matched"},
            "verified_skills": {"score": verified_pts, "max": 250, "label": "Verified Skills (Quiz + Code)", "note": f"{round(avg_ver * 100)}% avg verified level"},
            "interview": {"score": interview_pts, "max": 150, "label": "Interview Performance", "locked": interview_locked, "note": "Complete 1 mock interview to unlock" if interview_locked else f"Avg of last {len(completed)} interview(s)"},
            "experience": {"score": exp_pts, "max": 100, "label": "Experience", "note": f"{years:g} yrs (5 yrs = max)"},
            "education": {"score": edu_pts, "max": 60, "label": "Education", "note": profile.get("education") or "UG"},
            "certifications": {"score": cert_pts, "max": 40, "label": "Certifications & Projects", "note": f"{certs} listed (5 = max)"},
        },
    }
