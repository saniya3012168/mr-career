import re

from flask import Blueprint, jsonify, request

from config import Config
from db import query_all
from middleware.auth_guard import require_auth
from services.extractor import extract_skills
from services.parser import extract_text_from_bytes

ats_bp = Blueprint("ats", __name__)

VERBS = ["built", "developed", "designed", "implemented", "created", "led", "improved",
         "optimized", "automated", "deployed", "analyzed", "managed", "reduced", "increased", "tested"]


@ats_bp.post("/api/ats/check")
@require_auth
def check():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify({"error": "Choose a PDF or DOCX resume."}), 400
    raw = f.read()
    if len(raw) > Config.MAX_UPLOAD_BYTES:
        return jsonify({"error": "File is larger than 5 MB."}), 400
    try:
        text = extract_text_from_bytes(f.filename, raw)
    except Exception:
        return jsonify({"error": "Could not read this file. Upload a PDF or DOCX."}), 400
    if len(text) < 100:
        return jsonify({"error": "Very little text found. A scanned image resume cannot be read."}), 400

    low = text.lower()
    words = len(text.split())
    skills = extract_skills(text, query_all("SELECT id, name, category FROM skills"))
    verbs = [v for v in VERBS if re.search(rf"\b{v}\b", low)]
    numbers = len(re.findall(r"\d+\s?%|\b\d[\d,]*\+? (?:\w+ )?(?:users|students|records|requests|projects|clients)", low))
    tips = []

    def rule(ok, points, tip):
        if not ok:
            tips.append(tip)
        return points if ok else 0

    contact = (rule(re.search(r"[\w.+-]+@[\w-]+\.\w+", text), 5, "Add an email address.")
               + rule(re.search(r"\d[\d\s-]{8,}\d", text), 5, "Add a phone number.")
               + rule("linkedin" in low or "github" in low, 5, "Add a LinkedIn or GitHub link."))
    sections = sum(rule(any(k in low for k in keys), 5, f"Add a {name} section.") for name, keys in [
        ("Education", ["education"]), ("Skills", ["skills"]), ("Projects", ["project"]),
        ("Experience", ["experience", "internship"]), ("Certifications", ["certification", "certificate"])])
    skill_points = min(25, len(skills) * 25 // 10)
    if len(skills) < 10:
        tips.append("List more of the skills you really have (aim for at least 10).")
    impact = min(15, len(verbs) * 3) + min(10, numbers * 5)
    if len(verbs) < 5:
        tips.append("Start project points with action words such as Built, Designed or Improved.")
    if numbers < 2:
        tips.append("Show results with numbers, such as users served or time saved.")
    length = rule(200 <= words <= 800, 10, "Keep the resume between 200 and 800 words.")

    groups = {}
    for s in skills:
        groups[s["category"] or "Other"] = groups.get(s["category"] or "Other", 0) + 1
    parts = [("Contact", contact, 15), ("Sections", sections, 25), ("Skills", skill_points, 25),
             ("Impact", impact, 25), ("Length", length, 10)]
    return jsonify({
        "score": sum(p for _, p, _ in parts),
        "breakdown": [{"name": n, "percent": round(p * 100 / m)} for n, p, m in parts],
        "skill_groups": [{"name": n, "count": c} for n, c in sorted(groups.items(), key=lambda x: -x[1])],
        "skills": [s["skill_name"] for s in skills],
        "words": words, "verbs": len(verbs), "numbers": numbers, "tips": tips,
    })
