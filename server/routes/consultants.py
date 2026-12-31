"""Consultant Directory & Consultant (Employee) Self-Service Portal routes."""
import json

from flask import Blueprint, g, jsonify, request

from db import _now_iso, execute, parse_json, query_all, query_one
from middleware.auth_guard import optional_auth, require_auth
from middleware.role_guard import require_role

consultants_bp = Blueprint("consultants", __name__, url_prefix="/api")

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _format_consultant(c: dict) -> dict:
    return {
        "id": c["id"],
        "user_id": c.get("user_id"),
        "name": c["name"],
        "email": c["email"],
        "title": c["title"],
        "avatar_url": c["avatar_url"] or "/assets/priya.jpg",
        "bio": c["bio"],
        "specializations": parse_json(c.get("specializations_json"), []),
        "languages": parse_json(c.get("languages_json"), ["English"]),
        "modes": parse_json(c.get("modes_json"), ["chat", "audio", "video"]),
        "experience_years": c["experience_years"],
        "rate_per_min": c["rate_per_min"],
        "slot_price_15m": c["slot_price_15m"],
        "slot_price_30m": c["slot_price_30m"],
        "slot_price_60m": c["slot_price_60m"],
        "commission_pct": c.get("commission_pct", 20),
        "status": c["status"],
        "rating_avg": round(float(c["rating_avg"] or 4.8), 2),
        "reviews_count": int(c["reviews_count"] or 0),
        "total_sessions": int(c["total_sessions"] or 0),
        "is_verified": bool(c.get("is_verified", 1)),
        "is_active": bool(c.get("is_active", 1)),
    }


@consultants_bp.get("/consultants")
@optional_auth
def list_consultants():
    spec = (request.args.get("specialization") or "").strip().lower()
    lang = (request.args.get("language") or "").strip().lower()
    mode = (request.args.get("mode") or "").strip().lower()
    status = (request.args.get("status") or "").strip().lower()
    q = (request.args.get("q") or "").strip().lower()

    rows = query_all("SELECT * FROM consultants WHERE is_active = 1 ORDER BY CASE status WHEN 'online' THEN 1 WHEN 'busy' THEN 2 ELSE 3 END, rating_avg DESC")
    items = [_format_consultant(r) for r in rows]

    all_specs = sorted({s for it in items for s in it["specializations"]})
    all_langs = sorted({l for it in items for l in it["languages"]})

    if spec:
        items = [it for it in items if any(spec in s.lower() for s in it["specializations"])]
    if lang:
        items = [it for it in items if any(lang in l.lower() for l in it["languages"])]
    if mode:
        items = [it for it in items if mode in [m.lower() for m in it["modes"]]]
    if status:
        items = [it for it in items if it["status"] == status]
    if q:
        items = [it for it in items if q in it["name"].lower() or q in it["title"].lower() or any(q in s.lower() for s in it["specializations"])]

    return jsonify({"consultants": items, "specializations": all_specs, "languages": all_langs})


@consultants_bp.get("/consultants/<cid>")
@optional_auth
def get_consultant(cid):
    row = query_one("SELECT * FROM consultants WHERE id = ?", (cid,))
    if not row:
        return jsonify({"error": "Consultant not found."}), 404
    c = _format_consultant(row)
    avail = query_all("SELECT id, day_of_week, start_time, end_time, is_available FROM consultant_availability WHERE consultant_id = ? ORDER BY day_of_week, start_time", (cid,))
    for a in avail:
        a["day_name"] = DAYS[a["day_of_week"]] if 0 <= a["day_of_week"] < 7 else "Mon"
        a["is_available"] = bool(a["is_available"])
    reviews = query_all(
        """SELECT r.id, r.rating, r.comment, r.created_at, p.name as student_name
           FROM consultant_reviews r LEFT JOIN profiles p ON p.user_id = r.student_id
           WHERE r.consultant_id = ? ORDER BY r.created_at DESC LIMIT 20""",
        (cid,),
    )
    for rv in reviews:
        rv["student_name"] = (rv["student_name"] or "Student").split()[0]
    return jsonify({"consultant": c, "availability": avail, "reviews": reviews})


# ---------- Consultant (Employee) Self-Service Portal ----------
@consultants_bp.get("/consultant/dashboard")
@require_role("consultant")
def consultant_dashboard():
    c = query_one("SELECT * FROM consultants WHERE user_id = ?", (g.user_id,))
    if not c:
        return jsonify({"error": "No consultant profile linked to this account."}), 404
    apts = query_all(
        """SELECT a.*, p.name as student_name
           FROM appointments a LEFT JOIN profiles p ON p.user_id = a.student_id
           WHERE a.consultant_id = ? ORDER BY a.created_at DESC LIMIT 50""",
        (c["id"],),
    )
    for a in apts:
        a["career_brief"] = parse_json(a.pop("career_brief_json", None), {})
        a["net_earning"] = round(float(a["amount"] or 0) - float(a["agency_fee"] or 0))
    total_gross = sum(float(a["amount"] or 0) for a in apts if a["status"] == "completed")
    total_net = sum(a["net_earning"] for a in apts if a["status"] == "completed")
    avail = query_all("SELECT id, day_of_week, start_time, end_time, is_available FROM consultant_availability WHERE consultant_id = ? ORDER BY day_of_week, start_time", (c["id"],))
    for av in avail:
        av["day_name"] = DAYS[av["day_of_week"]] if 0 <= av["day_of_week"] < 7 else "Mon"
        av["is_available"] = bool(av["is_available"])
    return jsonify({
        "consultant": _format_consultant(c),
        "appointments": apts,
        "availability": avail,
        "stats": {
            "total_appointments": len(apts),
            "upcoming_count": sum(1 for a in apts if a["status"] in ("confirmed", "pending", "live")),
            "completed_count": sum(1 for a in apts if a["status"] == "completed"),
            "gross_revenue": round(total_gross),
            "net_earnings": round(total_net),
        },
    })


@consultants_bp.patch("/consultant/status")
@require_role("consultant")
def update_my_status():
    status = ((request.get_json(silent=True) or {}).get("status") or "").lower()
    if status not in ("online", "busy", "offline"):
        return jsonify({"error": "Invalid status. Choose online, busy, or offline."}), 400
    execute("UPDATE consultants SET status = ? WHERE user_id = ?", (status, g.user_id))
    return jsonify({"ok": True, "status": status})


@consultants_bp.put("/consultant/profile")
@require_role("consultant")
def update_my_consultant_profile():
    c = query_one("SELECT id FROM consultants WHERE user_id = ?", (g.user_id,))
    if not c:
        return jsonify({"error": "Consultant not found."}), 404
    data = request.get_json(silent=True) or {}
    execute(
        """UPDATE consultants SET bio=?, rate_per_min=?, slot_price_15m=?, slot_price_30m=?, slot_price_60m=?
           WHERE id=?""",
        (
            (data.get("bio") or "")[:800],
            max(10, int(data.get("rate_per_min") or 25)),
            max(99, int(data.get("slot_price_15m") or 299)),
            max(199, int(data.get("slot_price_30m") or 499)),
            max(299, int(data.get("slot_price_60m") or 899)),
            c["id"],
        ),
    )
    if isinstance(data.get("availability"), list):
        execute("DELETE FROM consultant_availability WHERE consultant_id = ?", (c["id"],))
        for slot in data["availability"]:
            execute(
                "INSERT INTO consultant_availability (consultant_id, day_of_week, start_time, end_time, is_available) VALUES (?, ?, ?, ?, ?)",
                (c["id"], int(slot["day_of_week"]), slot["start_time"], slot["end_time"], 1 if slot.get("is_available", True) else 0),
            )
    return jsonify({"ok": True})
