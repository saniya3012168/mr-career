"""Admin (Agency Owner) & Placement Batches (F9) routes.

STRICT PRIVACY RULE (A3): Admin endpoints NEVER return student raw resumes (`resumes.raw_text`)
or interview answer transcripts (`interview_turns.answer_text`). Only aggregate scores, verified
skills, progress metrics, bookings, and revenue data are exposed.
"""
import csv
import io
import json
import secrets

import bcrypt
from flask import Blueprint, Response, g, jsonify, request

from db import _gen_id, _now_iso, execute, parse_json, query_all, query_one
from middleware.auth_guard import require_auth
from middleware.role_guard import require_role

admin_bp = Blueprint("admin", __name__, url_prefix="/api")


@admin_bp.get("/admin/overview")
@require_role("admin")
def admin_overview():
    students_count = (query_one("SELECT COUNT(*) as c FROM profiles WHERE role = 'student'") or {}).get("c", 0)
    consultants_rows = query_all("SELECT * FROM consultants")
    apts = query_all("SELECT * FROM appointments")
    completed_apts = [a for a in apts if a["status"] == "completed"]
    gross_rev = sum(float(a["amount"] or 0) for a in apts if a["status"] in ("confirmed", "live", "completed"))
    agency_rev = sum(float(a["agency_fee"] or 0) for a in apts if a["status"] in ("confirmed", "live", "completed"))

    # Average student score
    latest_scores = query_all(
        """SELECT p.user_id,
                  (SELECT total FROM score_history sh WHERE sh.user_id = p.user_id ORDER BY sh.created_at DESC LIMIT 1) as score
           FROM profiles p WHERE p.role = 'student'"""
    )
    score_vals = [float(s["score"]) for s in latest_scores if s["score"] is not None]
    avg_score = round(sum(score_vals) / len(score_vals)) if score_vals else 0

    # Score distribution histogram
    bins = {"0-300": 0, "301-450": 0, "451-600": 0, "601-750": 0, "751-900": 0}
    for v in score_vals:
        if v <= 300: bins["0-300"] += 1
        elif v <= 450: bins["301-450"] += 1
        elif v <= 600: bins["451-600"] += 1
        elif v <= 750: bins["601-750"] += 1
        else: bins["751-900"] += 1

    # Top missing skills across all students
    all_occ_req = query_all("SELECT DISTINCT skill_id FROM occupation_skills")
    student_ids = [r["user_id"] for r in latest_scores]
    sk_names = {r["id"]: r["name"] for r in query_all("SELECT id, name FROM skills")}
    user_sk_rows = query_all("SELECT user_id, skill_id FROM user_skills")
    by_user = {}
    for ur in user_sk_rows:
        by_user.setdefault(ur["user_id"], set()).add(ur["skill_id"])

    missing_counts = {}
    if student_ids:
        for req in all_occ_req[:40]:
            sid = req["skill_id"]
            lacking = sum(1 for uid in student_ids if sid not in by_user.get(uid, set()))
            if lacking > 0:
                missing_counts[sk_names.get(sid, f"Skill {sid}")] = round((lacking / len(student_ids)) * 100)
    top_missing = sorted([{"skill": k, "pct_lacking": v} for k, v in missing_counts.items()], key=lambda x: -x["pct_lacking"])[:8]

    return jsonify({
        "kpis": {
            "total_students": students_count,
            "avg_skill_score": avg_score,
            "total_consultants": len(consultants_rows),
            "online_consultants": sum(1 for c in consultants_rows if c["status"] == "online" and c["is_active"]),
            "total_appointments": len(apts),
            "completed_appointments": len(completed_apts),
            "gross_booking_volume": round(gross_rev),
            "agency_commission_revenue": round(agency_rev),
            "students_below_400": sum(1 for v in score_vals if v < 400),
        },
        "score_histogram": [{"range": k, "count": v} for k, v in bins.items()],
        "top_missing_skills": top_missing,
    })


@admin_bp.get("/admin/students")
@require_role("admin")
def admin_list_students():
    """Privacy-safe student overview: scores, verified skill count, quizzes, interviews count ONLY."""
    search = (request.args.get("q") or "").strip().lower()
    rows = query_all(
        """SELECT p.user_id, p.name, p.email, p.city, p.education, p.experience_years, p.target_occupation_id, p.created_at,
                  o.title as target_role,
                  (SELECT total FROM score_history sh WHERE sh.user_id = p.user_id ORDER BY sh.created_at DESC LIMIT 1) as skill_score,
                  (SELECT COUNT(*) FROM user_skills us WHERE us.user_id = p.user_id) as skills_count,
                  (SELECT COUNT(*) FROM user_skills us WHERE us.user_id = p.user_id AND us.verified_level >= 1) as verified_count,
                  (SELECT COUNT(*) FROM quiz_attempts qa WHERE qa.user_id = p.user_id AND qa.passed = 1) as quizzes_passed,
                  (SELECT COUNT(*) FROM code_submissions cs WHERE cs.user_id = p.user_id AND cs.status = 'passed') as codes_solved,
                  (SELECT COUNT(*) FROM interview_sessions iv WHERE iv.user_id = p.user_id AND iv.status = 'completed') as interviews_done,
                  (SELECT balance FROM wallets w WHERE w.user_id = p.user_id) as wallet_balance
           FROM profiles p LEFT JOIN occupations o ON o.id = p.target_occupation_id
           WHERE p.role = 'student' ORDER BY skill_score DESC"""
    )
    if search:
        rows = [r for r in rows if search in (r["name"] or "").lower() or search in (r["email"] or "").lower() or search in (r["target_role"] or "").lower()]
    return jsonify({"students": rows, "privacy_note": "Resumes and interview transcripts are strictly private to students."})


@admin_bp.get("/admin/consultants")
@require_role("admin")
def admin_list_consultants():
    rows = query_all("SELECT * FROM consultants ORDER BY created_at DESC")
    for r in rows:
        r["specializations"] = parse_json(r.pop("specializations_json", None), [])
        r["languages"] = parse_json(r.pop("languages_json", None), [])
        r["modes"] = parse_json(r.pop("modes_json", None), [])
        r["is_active"] = bool(r["is_active"])
        r["is_verified"] = bool(r["is_verified"])
    return jsonify({"consultants": rows})


@admin_bp.post("/admin/consultants")
@require_role("admin")
def admin_create_consultant():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    title = (data.get("title") or "Career Consultant").strip()
    if not name or not email:
        return jsonify({"error": "Name and email are required."}), 400
    if query_one("SELECT id FROM consultants WHERE email = ?", (email,)):
        return jsonify({"error": "A consultant with this email already exists."}), 409

    now = _now_iso()
    uid = None
    if not query_one("SELECT id FROM users WHERE email = ?", (email,)):
        uid = _gen_id()
        pw = data.get("password") or "Consult@123"
        pw_hash = bcrypt.hashpw(pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        execute("INSERT INTO users (id, email, password_hash, role, created_at) VALUES (?, ?, ?, 'consultant', ?)", (uid, email, pw_hash, now))
        execute(
            "INSERT INTO profiles (id, user_id, name, email, role, education, experience_years, created_at, updated_at) VALUES (?, ?, ?, ?, 'consultant', 'PG', ?, ?, ?)",
            (_gen_id(), uid, name, email, float(data.get("experience_years") or 5), now, now),
        )
        execute("INSERT OR IGNORE INTO wallets (user_id, balance, currency, updated_at) VALUES (?, 0, 'INR', ?)", (uid, now))
    else:
        uid = query_one("SELECT id FROM users WHERE email = ?", (email,))["id"]

    cid = _gen_id()
    specs = data.get("specializations") or ["Career Guidance", "Interview Prep"]
    if isinstance(specs, str):
        specs = [s.strip() for s in specs.split(",") if s.strip()]
    langs = data.get("languages") or ["English", "Hindi"]
    if isinstance(langs, str):
        langs = [s.strip() for s in langs.split(",") if s.strip()]

    execute(
        """INSERT INTO consultants
           (id, user_id, name, email, title, avatar_url, bio, specializations_json, languages_json, modes_json,
            experience_years, rate_per_min, slot_price_15m, slot_price_30m, slot_price_60m,
            commission_pct, status, rating_avg, reviews_count, total_sessions, is_verified, is_active, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'online', 5.0, 0, 0, 1, 1, ?)""",
        (
            cid, uid, name, email, title, data.get("avatar_url") or "/assets/priya.jpg",
            data.get("bio") or "", json.dumps(specs), json.dumps(langs),
            json.dumps(data.get("modes") or ["chat", "audio", "video"]),
            float(data.get("experience_years") or 5),
            int(data.get("rate_per_min") or 25),
            int(data.get("slot_price_15m") or 299),
            int(data.get("slot_price_30m") or 499),
            int(data.get("slot_price_60m") or 899),
            float(data.get("commission_pct") or 20),
            now,
        ),
    )
    for dow in range(6):
        execute("INSERT INTO consultant_availability (consultant_id, day_of_week, start_time, end_time, is_available) VALUES (?, ?, '10:00', '18:00', 1)", (cid, dow))
    return jsonify({"ok": True, "id": cid}), 201


@admin_bp.patch("/admin/consultants/<cid>")
@require_role("admin")
def admin_update_consultant(cid):
    data = request.get_json(silent=True) or {}
    c = query_one("SELECT * FROM consultants WHERE id = ?", (cid,))
    if not c:
        return jsonify({"error": "Consultant not found."}), 404
    execute(
        """UPDATE consultants SET status=?, rate_per_min=?, slot_price_30m=?, commission_pct=?, is_active=?, title=?
           WHERE id=?""",
        (
            data.get("status", c["status"]),
            int(data.get("rate_per_min", c["rate_per_min"])),
            int(data.get("slot_price_30m", c["slot_price_30m"])),
            float(data.get("commission_pct", c["commission_pct"])),
            1 if data.get("is_active", bool(c["is_active"])) else 0,
            data.get("title", c["title"]),
            cid,
        ),
    )
    return jsonify({"ok": True})


@admin_bp.get("/admin/appointments")
@require_role("admin")
def admin_appointments():
    rows = query_all(
        """SELECT a.*, c.name as consultant_name, p.name as student_name
           FROM appointments a
           JOIN consultants c ON c.id = a.consultant_id
           LEFT JOIN profiles p ON p.user_id = a.student_id
           ORDER BY a.created_at DESC LIMIT 100"""
    )
    for r in rows:
        r["career_brief"] = parse_json(r.pop("career_brief_json", None), {})
    return jsonify({"appointments": rows})


@admin_bp.patch("/admin/appointments/<apt_id>")
@require_role("admin")
def admin_update_appointment(apt_id):
    data = request.get_json(silent=True) or {}
    status = data.get("status")
    if status not in ("pending", "confirmed", "live", "completed", "cancelled"):
        return jsonify({"error": "Invalid appointment status."}), 400
    execute("UPDATE appointments SET status = ? WHERE id = ?", (status, apt_id))
    return jsonify({"ok": True})


# ---------- Placement Batches (F9) + CSV Export ----------
@admin_bp.get("/batches")
@require_auth
def list_batches():
    if g.user_role == "admin":
        batches = query_all("SELECT * FROM batches ORDER BY created_at DESC")
        for b in batches:
            b["members_count"] = (query_one("SELECT COUNT(*) as c FROM batch_members WHERE batch_id = ?", (b["id"],)) or {}).get("c", 0)
        return jsonify({"batches": batches})
    else:
        batches = query_all(
            """SELECT b.*, bm.share_scores, bm.joined_at
               FROM batch_members bm JOIN batches b ON b.id = bm.batch_id
               WHERE bm.student_id = ?""",
            (g.user_id,),
        )
        return jsonify({"batches": batches})


@admin_bp.post("/batches")
@require_role("admin")
def create_batch():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    dept = (data.get("department") or "Computer Engineering").strip()
    if not name:
        return jsonify({"error": "Batch name is required."}), 400
    code = secrets.token_hex(3).upper()
    bid = _gen_id()
    execute("INSERT INTO batches (id, admin_id, name, department, join_code, created_at) VALUES (?, ?, ?, ?, ?, ?)", (bid, g.user_id, name, dept, code, _now_iso()))
    return jsonify({"ok": True, "id": bid, "join_code": code}), 201


@admin_bp.post("/batches/join")
@require_auth
def join_batch():
    data = request.get_json(silent=True) or {}
    code = (data.get("join_code") or "").strip().upper()
    share = 1 if data.get("share_scores", True) else 0
    b = query_one("SELECT * FROM batches WHERE join_code = ?", (code,))
    if not b:
        return jsonify({"error": "Invalid batch join code."}), 404
    execute("INSERT OR REPLACE INTO batch_members (batch_id, student_id, share_scores, joined_at) VALUES (?, ?, ?, ?)", (b["id"], g.user_id, share, _now_iso()))
    return jsonify({"ok": True, "batch": b})


@admin_bp.get("/admin/export/students.csv")
@require_role("admin")
def export_students_csv():
    rows = query_all(
        """SELECT p.name, p.email, p.city, p.education, o.title as target_role,
                  (SELECT total FROM score_history sh WHERE sh.user_id = p.user_id ORDER BY sh.created_at DESC LIMIT 1) as skill_score,
                  (SELECT COUNT(*) FROM user_skills us WHERE us.user_id = p.user_id AND us.verified_level >= 1) as verified_skills,
                  (SELECT COUNT(*) FROM quiz_attempts qa WHERE qa.user_id = p.user_id AND qa.passed = 1) as quizzes_passed,
                  (SELECT COUNT(*) FROM interview_sessions iv WHERE iv.user_id = p.user_id AND iv.status = 'completed') as interviews_done
           FROM profiles p LEFT JOIN occupations o ON o.id = p.target_occupation_id
           WHERE p.role = 'student' ORDER BY skill_score DESC"""
    )
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Name", "Email", "City", "Education", "Target Role", "Skill Score /900", "Verified Skills", "Quizzes Passed", "Interviews Done"])
    for r in rows:
        writer.writerow([r["name"], r["email"], r["city"], r["education"], r["target_role"], r["skill_score"] or 0, r["verified_skills"], r["quizzes_passed"], r["interviews_done"]])
    return Response(buf.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=mrcareer_students_report.csv"})
