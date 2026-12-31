"""Profile, Private Resumes (Owner-Only), Skills, and Notifications routes."""
import os
from datetime import date

from flask import Blueprint, g, jsonify, request

from config import Config
from db import _gen_id, _now_iso, execute, query_all, query_one
from middleware.auth_guard import require_auth
from services.badges_service import check_and_award_badges
from services.extractor import extract_skills
from services.parser import extract_text_from_bytes
from services.skill_verifier import compute_and_record_score

profile_bp = Blueprint("profile", __name__, url_prefix="/api")


@profile_bp.get("/profile/me")
@require_auth
def get_profile():
    prof = query_one("SELECT * FROM profiles WHERE user_id = ?", (g.user_id,)) or {}
    badges = query_all(
        """SELECT b.code, b.name, b.description, b.icon, ub.earned_at
           FROM user_badges ub JOIN badges b ON b.id = ub.badge_id
           WHERE ub.user_id = ? ORDER BY ub.earned_at DESC""",
        (g.user_id,),
    )
    return jsonify({"profile": prof, "badges": badges})


@profile_bp.put("/profile/me")
@require_auth
def update_profile():
    data = request.get_json(silent=True) or {}
    fields = {
        "name": (data.get("name") or "").strip()[:120],
        "phone": (data.get("phone") or "").strip()[:30],
        "education": data.get("education") if data.get("education") in ("Diploma", "UG", "PG") else "UG",
        "experience_years": max(0.0, min(50.0, float(data.get("experience_years") or 0))),
        "certifications_count": max(0, min(50, int(data.get("certifications_count") or 0))),
        "interests": (data.get("interests") or "").strip()[:300],
        "city": (data.get("city") or "").strip()[:80],
        "bio": (data.get("bio") or "").strip()[:600],
        "opt_in_leaderboard": 1 if data.get("opt_in_leaderboard", True) else 0,
    }
    target_occ = data.get("target_occupation_id")
    if target_occ is not None:
        execute("UPDATE profiles SET target_occupation_id = ? WHERE user_id = ?", (int(target_occ), g.user_id))
    execute(
        """UPDATE profiles SET name=?, phone=?, education=?, experience_years=?,
           certifications_count=?, interests=?, city=?, bio=?, opt_in_leaderboard=?, updated_at=?
           WHERE user_id=?""",
        (
            fields["name"], fields["phone"], fields["education"], fields["experience_years"],
            fields["certifications_count"], fields["interests"], fields["city"], fields["bio"],
            fields["opt_in_leaderboard"], _now_iso(), g.user_id,
        ),
    )
    score = compute_and_record_score(g.user_id, record_history=True)
    return jsonify({"ok": True, "profile": query_one("SELECT * FROM profiles WHERE user_id = ?", (g.user_id,)), "score": score})


# ---------- Resumes (STRICTLY OWNER ONLY) ----------
@profile_bp.get("/resume/latest")
@require_auth
def get_latest_resume():
    res = query_one("SELECT id, file_name, raw_text, uploaded_at FROM resumes WHERE user_id = ? ORDER BY uploaded_at DESC LIMIT 1", (g.user_id,))
    return jsonify({"resume": res})


@profile_bp.post("/resume/upload")
@require_auth
def upload_resume():
    file_name = "pasted_resume.txt"
    raw_text = ""
    if request.files and "file" in request.files:
        f = request.files["file"]
        file_name = f.filename or "resume.pdf"
        raw_bytes = f.read()
        if len(raw_bytes) > Config.MAX_UPLOAD_BYTES:
            return jsonify({"error": "File is larger than 5 MB. Please upload a smaller PDF or DOCX."}), 400
        try:
            raw_text = extract_text_from_bytes(file_name, raw_bytes)
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 400
        except Exception as e:
            return jsonify({"error": f"Could not parse file: {e}"}), 400
        # Save locally under owner directory
        os.makedirs(os.path.join(Config.UPLOAD_DIR, g.user_id), exist_ok=True)
        safe_name = f"{_gen_id()[:8]}_{os.path.basename(file_name)}"
        save_path = os.path.join(Config.UPLOAD_DIR, g.user_id, safe_name)
        with open(save_path, "wb") as out:
            out.write(raw_bytes)
    else:
        data = request.get_json(silent=True) or {}
        raw_text = (data.get("raw_text") or "").strip()
        file_name = (data.get("file_name") or "resume_text.txt")[:120]
        save_path = "text_paste"

    if not raw_text or len(raw_text) < 20:
        return jsonify({"error": "Resume text looks empty. Please upload a text-based PDF/DOCX or paste at least a short summary."}), 400

    rid = _gen_id()
    execute(
        "INSERT INTO resumes (id, user_id, file_name, file_path, raw_text, uploaded_at) VALUES (?, ?, ?, ?, ?, ?)",
        (rid, g.user_id, file_name, save_path, raw_text[:25000], _now_iso()),
    )
    master = query_all("SELECT id, name, category FROM skills")
    extracted = extract_skills(raw_text, master)
    today = date.today().isoformat()
    for sk in extracted:
        existing = query_one("SELECT id FROM user_skills WHERE user_id = ? AND skill_id = ?", (g.user_id, sk["skill_id"]))
        if not existing:
            execute(
                "INSERT INTO user_skills (id, user_id, skill_id, level, source, verified_level, last_used) VALUES (?, ?, ?, 3, 'auto', 0, ?)",
                (_gen_id(), g.user_id, sk["skill_id"], today),
            )
    score = compute_and_record_score(g.user_id, record_history=True)
    new_badges = check_and_award_badges(g.user_id)
    return jsonify({
        "resume": {"id": rid, "file_name": file_name, "raw_text": raw_text[:25000], "uploaded_at": _now_iso()},
        "extracted_skills": extracted,
        "score": score,
        "new_badges": new_badges,
    }), 201


@profile_bp.put("/resume/<resume_id>")
@require_auth
def update_resume_text(resume_id):
    row = query_one("SELECT id, user_id FROM resumes WHERE id = ?", (resume_id,))
    if not row or row["user_id"] != g.user_id:
        return jsonify({"error": "Resume not found."}), 404
    raw_text = ((request.get_json(silent=True) or {}).get("raw_text") or "").strip()[:25000]
    if not raw_text:
        return jsonify({"error": "Resume text cannot be empty."}), 400
    execute("UPDATE resumes SET raw_text = ? WHERE id = ?", (raw_text, resume_id))
    return jsonify({"ok": True})


# ---------- Skills ----------
@profile_bp.get("/skills/catalog")
def skills_catalog():
    rows = query_all("SELECT id, name, category FROM skills ORDER BY category, name")
    return jsonify({"skills": rows})


@profile_bp.get("/skills/me")
@require_auth
def get_my_skills():
    rows = query_all(
        """SELECT us.id, us.skill_id, s.name, s.category, us.level, us.source, us.verified_level, us.last_used
           FROM user_skills us JOIN skills s ON s.id = us.skill_id
           WHERE us.user_id = ? ORDER BY us.verified_level DESC, s.name""",
        (g.user_id,),
    )
    return jsonify({"skills": rows})


@profile_bp.post("/skills/extract")
@require_auth
def run_skill_extract():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        r = query_one("SELECT raw_text FROM resumes WHERE user_id = ? ORDER BY uploaded_at DESC LIMIT 1", (g.user_id,))
        text = (r or {}).get("raw_text", "")
    master = query_all("SELECT id, name, category FROM skills")
    extracted = extract_skills(text, master)
    today = date.today().isoformat()
    for sk in extracted:
        existing = query_one("SELECT id FROM user_skills WHERE user_id = ? AND skill_id = ?", (g.user_id, sk["skill_id"]))
        if not existing:
            execute(
                "INSERT INTO user_skills (id, user_id, skill_id, level, source, verified_level, last_used) VALUES (?, ?, ?, 3, 'auto', 0, ?)",
                (_gen_id(), g.user_id, sk["skill_id"], today),
            )
    score = compute_and_record_score(g.user_id, record_history=True)
    return jsonify({"extracted": extracted, "score": score})


@profile_bp.put("/skills/me")
@require_auth
def save_my_skills():
    data = request.get_json(silent=True) or {}
    skills_in = data.get("skills") or []
    keep_ids = set()
    today = date.today().isoformat()
    for item in skills_in:
        sid = int(item["skill_id"])
        lvl = max(1, min(5, int(item.get("level", 3))))
        keep_ids.add(sid)
        existing = query_one("SELECT id FROM user_skills WHERE user_id = ? AND skill_id = ?", (g.user_id, sid))
        if existing:
            execute("UPDATE user_skills SET level = ?, last_used = ? WHERE id = ?", (lvl, today, existing["id"]))
        else:
            execute(
                "INSERT INTO user_skills (id, user_id, skill_id, level, source, verified_level, last_used) VALUES (?, ?, ?, ?, 'manual', 0, ?)",
                (_gen_id(), g.user_id, sid, lvl, today),
            )
    if data.get("replace", False):
        cur = query_all("SELECT id, skill_id FROM user_skills WHERE user_id = ?", (g.user_id,))
        for r in cur:
            if r["skill_id"] not in keep_ids:
                execute("DELETE FROM user_skills WHERE id = ?", (r["id"],))
    score = compute_and_record_score(g.user_id, record_history=True)
    return jsonify({"ok": True, "score": score})


# ---------- Notifications ----------
@profile_bp.get("/notifications")
@require_auth
def list_notifications():
    rows = query_all("SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 25", (g.user_id,))
    return jsonify({"notifications": rows})


@profile_bp.post("/notifications/read-all")
@require_auth
def mark_all_read():
    execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (g.user_id,))
    return jsonify({"ok": True})
