import re

from flask import Blueprint, jsonify, request

from db import query_all
from middleware.auth_guard import require_auth
from services.extractor import extract_skills

ats_bp = Blueprint("ats", __name__)


@ats_bp.post("/api/ats/check")
@require_auth
def check():
    data = request.get_json(silent=True) or {}
    resume = str(data.get("resume") or "").strip()[:20000]
    job = str(data.get("job") or "").strip()[:20000]
    if len(resume) < 100:
        return jsonify({"error": "Paste your full resume text (at least 100 characters)."}), 400

    skills = query_all("SELECT id, name, category FROM skills")
    have = {s["skill_name"] for s in extract_skills(resume, skills)}
    want = {s["skill_name"] for s in extract_skills(job, skills)}
    low = resume.lower()

    checks = [  # (passed, points, advice if failed)
        (bool(re.search(r"[\w.+-]+@[\w-]+\.\w+", resume)), 10, "Add an email address."),
        (bool(re.search(r"\d[\d\s-]{8,}\d", resume)), 10, "Add a phone number."),
        ("education" in low, 10, "Add an Education section."),
        ("skills" in low, 10, "Add a Skills section."),
        ("project" in low or "experience" in low, 10, "Add Projects or Experience."),
        (bool(re.search(r"\d+\s?%|\b\d+\+? (users|students|records|requests)", low)), 10, "Add measurable results, such as numbers or percentages."),
        (200 <= len(resume.split()) <= 800, 10, "Keep the resume between 200 and 800 words."),
    ]
    base = sum(p for ok, p, _ in checks if ok)
    if want:  # 70 points for format, 30 for matching the job description
        score = base + round(30 * len(have & want) / len(want))
    else:
        score = round(base * 100 / 70)
    return jsonify({
        "score": score,
        "tips": [tip for ok, _, tip in checks if not ok],
        "matched": sorted(have & want),
        "missing": sorted(want - have),
        "job_skills_found": bool(want),
    })
