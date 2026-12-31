"""Appointment Booking (Astrotalk-style instant per-min + scheduled slots),
Live Session Chat Room, Billing Settlement, and Ratings/Reviews routes.
"""
import json
import math
import secrets
from datetime import datetime

from flask import Blueprint, g, jsonify, request

from db import _gen_id, _now_iso, execute, parse_json, query_all, query_one
from middleware.auth_guard import require_auth
from services.badges_service import check_and_award_badges
from services.gap_analyzer import analyze_gap
from services.skill_verifier import compute_and_record_score

appointments_bp = Blueprint("appointments", __name__, url_prefix="/api/appointments")


def _build_privacy_safe_brief(student_id: str) -> dict:
    """Attaches Career Brief (score, role, top skill gaps) — NEVER exposes raw resume or interview transcript!"""
    prof = query_one("SELECT name, education, experience_years, target_occupation_id FROM profiles WHERE user_id = ?", (student_id,)) or {}
    sc = compute_and_record_score(student_id, record_history=False)
    occ = sc.get("occupation") or {"id": 1, "title": "Career Explorer"}
    user_skills = query_all("SELECT us.*, s.name, s.category FROM user_skills us JOIN skills s ON s.id = us.skill_id WHERE us.user_id = ?", (student_id,))
    req_skills = query_all("SELECT os.skill_id, os.weight, os.required_level, s.name, s.category FROM occupation_skills os JOIN skills s ON s.id = os.skill_id WHERE os.occupation_id = ?", (occ["id"],))
    gap = analyze_gap(user_skills, req_skills)
    return {
        "student_name": prof.get("name") or "Student",
        "education": prof.get("education") or "UG",
        "experience_years": prof.get("experience_years") or 0,
        "target_role": occ["title"],
        "skill_score": sc["total"],
        "top_gaps": [m["name"] for m in gap["missing"][:4]],
        "verified_skills": [u["name"] for u in user_skills if (u.get("verified_level") or 0) >= 1][:6],
    }


@appointments_bp.get("")
@require_auth
def list_my_appointments():
    if g.user_role == "admin":
        rows = query_all(
            """SELECT a.*, c.name as consultant_name, c.avatar_url as consultant_avatar, c.title as consultant_title, p.name as student_name
               FROM appointments a
               JOIN consultants c ON c.id = a.consultant_id
               LEFT JOIN profiles p ON p.user_id = a.student_id
               ORDER BY a.created_at DESC LIMIT 100"""
        )
    elif g.user_role == "consultant":
        c = query_one("SELECT id FROM consultants WHERE user_id = ?", (g.user_id,))
        if not c:
            return jsonify({"appointments": []})
        rows = query_all(
            """SELECT a.*, c.name as consultant_name, c.avatar_url as consultant_avatar, c.title as consultant_title, p.name as student_name
               FROM appointments a
               JOIN consultants c ON c.id = a.consultant_id
               LEFT JOIN profiles p ON p.user_id = a.student_id
               WHERE a.consultant_id = ? ORDER BY a.created_at DESC""",
            (c["id"],),
        )
    else:
        rows = query_all(
            """SELECT a.*, c.name as consultant_name, c.avatar_url as consultant_avatar, c.title as consultant_title,
                      (SELECT rating FROM consultant_reviews r WHERE r.appointment_id = a.id) as my_rating
               FROM appointments a
               JOIN consultants c ON c.id = a.consultant_id
               WHERE a.student_id = ? ORDER BY a.created_at DESC""",
            (g.user_id,),
        )
    for r in rows:
        r["career_brief"] = parse_json(r.pop("career_brief_json", None), {})
    return jsonify({"appointments": rows})


@appointments_bp.post("/book")
@require_auth
def book_appointment():
    data = request.get_json(silent=True) or {}
    cid = data.get("consultant_id")
    booking_type = (data.get("booking_type") or "scheduled").lower()  # instant | scheduled
    mode = (data.get("mode") or "video").lower()  # chat | audio | video
    duration = int(data.get("duration_min") or (10 if booking_type == "instant" else 30))
    scheduled_at = data.get("scheduled_at") or _now_iso()
    topic = (data.get("topic") or "Career guidance & skill roadmap").strip()[:240]

    c = query_one("SELECT * FROM consultants WHERE id = ? AND is_active = 1", (cid,))
    if not c:
        return jsonify({"error": "Consultant not found or inactive."}), 404
    if booking_type == "instant" and c["status"] == "offline":
        return jsonify({"error": f"{c['name']} is currently offline. Please book a scheduled slot instead."}), 400

    # Calculate cost
    if booking_type == "instant":
        rate_per_min = int(c["rate_per_min"])
        hold_amount = rate_per_min * 5  # Require min 5 minutes balance up front
        amount = hold_amount
    else:
        rate_per_min = 0
        price_map = {15: c["slot_price_15m"], 30: c["slot_price_30m"], 60: c["slot_price_60m"]}
        amount = int(price_map.get(duration, c["slot_price_30m"]))
        hold_amount = amount

    wallet = query_one("SELECT balance FROM wallets WHERE user_id = ?", (g.user_id,))
    bal = int((wallet or {}).get("balance", 0))
    if bal < hold_amount:
        return jsonify({
            "error": f"Insufficient wallet balance (₹{bal}). Please recharge at least ₹{hold_amount - bal} to book this session.",
            "needed": hold_amount - bal,
        }), 402

    # Deduct from wallet & record ledger
    now = _now_iso()
    apt_id = _gen_id()
    agency_fee = round(amount * (float(c["commission_pct"] or 20) / 100.0))
    room_code = f"MRC-{secrets.token_hex(3).upper()}"
    brief = _build_privacy_safe_brief(g.user_id)

    execute("UPDATE wallets SET balance = balance - ?, updated_at = ? WHERE user_id = ?", (amount, now, g.user_id))
    execute(
        "INSERT INTO wallet_transactions (id, user_id, type, amount, description, reference_id, payment_gateway, created_at) VALUES (?, ?, 'debit', ?, ?, ?, 'wallet', ?)",
        (_gen_id(), g.user_id, amount, f"{'Instant' if booking_type == 'instant' else f'{duration}-min'} {mode.title()} with {c['name']}", apt_id, now),
    )

    init_status = "live" if booking_type == "instant" else "confirmed"
    execute(
        """INSERT INTO appointments
           (id, student_id, consultant_id, booking_type, mode, scheduled_at, duration_min,
            rate_per_min, amount, agency_fee, status, topic, career_brief_json, room_code, started_at, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            apt_id, g.user_id, cid, booking_type, mode, scheduled_at, duration,
            rate_per_min, amount, agency_fee, init_status, topic, json.dumps(brief), room_code,
            now if init_status == "live" else None, now,
        ),
    )
    # Seed warm opening message from consultant
    if c.get("user_id"):
        execute(
            "INSERT INTO consultation_messages (id, appointment_id, sender_id, sender_role, message, created_at) VALUES (?, ?, ?, 'consultant', ?, ?)",
            (
                _gen_id(), apt_id, c["user_id"],
                f"Hello {brief['student_name'].split()[0]}! I've reviewed your Career Brief ({brief['skill_score']}/900 for {brief['target_role']}). Let's dive right into: {topic}.",
                now,
            ),
        )
        execute(
            "INSERT INTO notifications (id, user_id, title, body, type, is_read, created_at) VALUES (?, ?, ?, ?, 'booking', 0, ?)",
            (_gen_id(), c["user_id"], f"New {booking_type.title()} Booking", f"{brief['student_name']} booked a {mode} session on '{topic}'.", now),
        )

    new_wallet = query_one("SELECT balance FROM wallets WHERE user_id = ?", (g.user_id,))
    return jsonify({
        "appointment_id": apt_id,
        "room_code": room_code,
        "status": init_status,
        "wallet_balance": (new_wallet or {}).get("balance", 0),
        "career_brief": brief,
    }), 201


@appointments_bp.get("/<apt_id>")
@require_auth
def get_appointment_detail(apt_id):
    a = query_one(
        """SELECT a.*, c.name as consultant_name, c.avatar_url as consultant_avatar,
                  c.title as consultant_title, c.user_id as consultant_user_id,
                  c.rate_per_min as consultant_rate, c.rating_avg as consultant_rating,
                  p.name as student_name
           FROM appointments a
           JOIN consultants c ON c.id = a.consultant_id
           LEFT JOIN profiles p ON p.user_id = a.student_id
           WHERE a.id = ?""",
        (apt_id,),
    )
    if not a:
        return jsonify({"error": "Appointment not found."}), 404
    if g.user_role != "admin" and a["student_id"] != g.user_id and a["consultant_user_id"] != g.user_id:
        return jsonify({"error": "Access denied."}), 403
    a["career_brief"] = parse_json(a.pop("career_brief_json", None), {})
    # Messages are private to student & consultant participants
    msgs = (
        query_all("SELECT id, sender_id, sender_role, message, created_at FROM consultation_messages WHERE appointment_id = ? ORDER BY created_at ASC", (apt_id,))
        if (a["student_id"] == g.user_id or a["consultant_user_id"] == g.user_id)
        else []
    )
    review = query_one("SELECT rating, comment, created_at FROM consultant_reviews WHERE appointment_id = ?", (apt_id,))
    return jsonify({"appointment": a, "messages": msgs, "review": review})


@appointments_bp.post("/<apt_id>/messages")
@require_auth
def send_message(apt_id):
    a = query_one(
        "SELECT a.*, c.user_id as consultant_user_id, c.name as consultant_name FROM appointments a JOIN consultants c ON c.id = a.consultant_id WHERE a.id = ?",
        (apt_id,),
    )
    if not a:
        return jsonify({"error": "Appointment not found."}), 404
    if a["student_id"] != g.user_id and a["consultant_user_id"] != g.user_id:
        return jsonify({"error": "Only session participants can send messages."}), 403

    text = ((request.get_json(silent=True) or {}).get("message") or "").strip()[:1500]
    if not text:
        return jsonify({"error": "Message cannot be empty."}), 400
    role = "consultant" if g.user_id == a["consultant_user_id"] else "student"
    mid = _gen_id()
    now = _now_iso()
    execute(
        "INSERT INTO consultation_messages (id, appointment_id, sender_id, sender_role, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (mid, apt_id, g.user_id, role, text, now),
    )
    return jsonify({"message": {"id": mid, "sender_id": g.user_id, "sender_role": role, "message": text, "created_at": now}}), 201


@appointments_bp.post("/<apt_id>/complete")
@require_auth
def complete_appointment(apt_id):
    a = query_one(
        "SELECT a.*, c.user_id as consultant_user_id, c.commission_pct FROM appointments a JOIN consultants c ON c.id = a.consultant_id WHERE a.id = ?",
        (apt_id,),
    )
    if not a:
        return jsonify({"error": "Appointment not found."}), 404
    if g.user_role != "admin" and a["student_id"] != g.user_id and a["consultant_user_id"] != g.user_id:
        return jsonify({"error": "Access denied."}), 403

    data = request.get_json(silent=True) or {}
    notes = (data.get("consultant_notes") or a.get("consultant_notes") or "").strip()[:2000]
    now = _now_iso()
    # Billing time comes from the server clock, never from the browser.
    billed_minutes = int(a["duration_min"] or 5)
    if a["booking_type"] == "instant" and a["started_at"]:
        parse = lambda t: datetime.fromisoformat(str(t).replace("Z", "+00:00")).replace(tzinfo=None)
        billed_minutes = min(180, max(1, math.ceil((parse(now) - parse(a["started_at"])).total_seconds() / 60)))
    if not execute("UPDATE appointments SET status='completed' WHERE id = ? AND status IN ('live','confirmed')", (apt_id,)):
        return jsonify({"error": "This session is already closed."}), 409

    # For instant per-minute billing, refund unused hold or charge extra minutes cleanly
    final_amount = int(a["amount"] or 0)
    if a["booking_type"] == "instant" and int(a["rate_per_min"] or 0) > 0:
        actual_cost = billed_minutes * int(a["rate_per_min"])
        diff = actual_cost - final_amount
        if diff < 0:
            execute("UPDATE wallets SET balance = balance + ?, updated_at = ? WHERE user_id = ?", (abs(diff), now, a["student_id"]))
            execute(
                "INSERT INTO wallet_transactions (id, user_id, type, amount, description, reference_id, payment_gateway, created_at) VALUES (?, ?, 'refund', ?, 'Unused instant-session balance refund', ?, 'wallet', ?)",
                (_gen_id(), a["student_id"], abs(diff), apt_id, now),
            )
            final_amount = actual_cost
        elif diff > 0:
            w = query_one("SELECT balance FROM wallets WHERE user_id = ?", (a["student_id"],))
            chargeable = min(diff, int((w or {}).get("balance", 0)))
            if chargeable > 0:
                execute("UPDATE wallets SET balance = balance - ?, updated_at = ? WHERE user_id = ?", (chargeable, now, a["student_id"]))
                execute(
                    "INSERT INTO wallet_transactions (id, user_id, type, amount, description, reference_id, payment_gateway, created_at) VALUES (?, ?, 'debit', ?, 'Instant session extended minutes', ?, 'wallet', ?)",
                    (_gen_id(), a["student_id"], chargeable, apt_id, now),
                )
            final_amount += chargeable

    agency_fee = round(final_amount * (float(a["commission_pct"] or 20) / 100.0))
    execute(
        "UPDATE appointments SET status='completed', consultant_notes=?, billed_minutes=?, amount=?, agency_fee=?, ended_at=? WHERE id=?",
        (notes, billed_minutes, final_amount, agency_fee, now, apt_id),
    )
    execute("UPDATE consultants SET total_sessions = total_sessions + 1 WHERE id = ?", (a["consultant_id"],))
    check_and_award_badges(a["student_id"])
    return jsonify({"ok": True, "final_amount": final_amount, "billed_minutes": billed_minutes})


@appointments_bp.post("/<apt_id>/review")
@require_auth
def review_appointment(apt_id):
    a = query_one("SELECT * FROM appointments WHERE id = ? AND student_id = ?", (apt_id, g.user_id))
    if not a:
        return jsonify({"error": "Appointment not found."}), 404
    data = request.get_json(silent=True) or {}
    rating = max(1, min(5, int(data.get("rating") or 5)))
    comment = (data.get("comment") or "").strip()[:500]
    existing = query_one("SELECT id FROM consultant_reviews WHERE appointment_id = ?", (apt_id,))
    if existing:
        execute("UPDATE consultant_reviews SET rating = ?, comment = ? WHERE id = ?", (rating, comment, existing["id"]))
    else:
        execute(
            "INSERT INTO consultant_reviews (id, appointment_id, student_id, consultant_id, rating, comment, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (_gen_id(), apt_id, g.user_id, a["consultant_id"], rating, comment, _now_iso()),
        )
    # Recompute consultant average rating
    agg = query_one("SELECT AVG(rating) as avg_r, COUNT(*) as cnt FROM consultant_reviews WHERE consultant_id = ?", (a["consultant_id"],))
    if agg and agg["cnt"]:
        execute("UPDATE consultants SET rating_avg = ?, reviews_count = ? WHERE id = ?", (round(float(agg["avg_r"]), 2), int(agg["cnt"]), a["consultant_id"]))
    return jsonify({"ok": True})
