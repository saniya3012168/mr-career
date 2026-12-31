"""Authentication routes supporting 3 roles: Student, Consultant, and Admin."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from flask import Blueprint, g, jsonify, request

from config import Config
from db import _gen_id, _now_iso, execute, query_one
from middleware.auth_guard import require_auth

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _issue_local_jwt(user_id: str, email: str, role: str) -> str:
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=Config.JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm="HS256")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    name = (data.get("name") or "").strip()
    role = (data.get("role") or "student").strip().lower()

    if not email or "@" not in email:
        return jsonify({"error": "Please enter a valid email address."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long."}), 400
    if not name:
        name = email.split("@")[0].replace(".", " ").title()

    # Security: Admin accounts cannot be self-registered publicly!
    if role == "admin":
        return jsonify({"error": "Admin accounts are provisioned by the agency owner. Use the Admin Login tab."}), 403
    if role not in ("student", "consultant"):
        role = "student"

    if Config.DB_MODE != "local_sqlite":
        return jsonify({"error": "Please use Supabase Auth on the client when connected to live Supabase."}), 400

    if query_one("SELECT id FROM users WHERE email = ?", (email,)):
        return jsonify({"error": "An account with this email already exists."}), 409

    pw_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    uid = _gen_id()
    now = _now_iso()
    execute(
        "INSERT INTO users (id, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
        (uid, email, pw_hash, role, now),
    )
    execute(
        """INSERT INTO profiles (id, user_id, name, email, role, education, experience_years,
           certifications_count, city, opt_in_leaderboard, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, 'UG', 0, 0, 'Bengaluru', 1, ?, ?)""",
        (_gen_id(), uid, name, email, role, now, now),
    )
    # Give new students starter wallet credits to try instant consultation
    starter = 1000 if role == "student" else 0
    execute("INSERT INTO wallets (user_id, balance, currency, updated_at) VALUES (?, ?, 'INR', ?)", (uid, starter, now))
    if starter > 0:
        execute(
            "INSERT INTO wallet_transactions (id, user_id, type, amount, description, reference_id, payment_gateway, created_at) VALUES (?, ?, 'credit', ?, 'Welcome Bonus Credits', 'NEWUSER', 'promo', ?)",
            (_gen_id(), uid, starter, now),
        )
    if role == "consultant":
        execute(
            """INSERT INTO consultants (id, user_id, name, email, title, avatar_url, bio,
               specializations_json, languages_json, modes_json, experience_years,
               rate_per_min, slot_price_15m, slot_price_30m, slot_price_60m,
               commission_pct, status, rating_avg, reviews_count, total_sessions, is_verified, is_active, created_at)
               VALUES (?, ?, ?, ?, 'Career Consultant', '/assets/rohan.jpg', 'New agency consultant ready to mentor students.',
               '["Career Guidance","Resume Review"]', '["English","Hindi"]', '["chat","audio","video"]',
               3, 25, 299, 499, 899, 20, 'offline', 5.0, 0, 0, 0, 0, ?)""",
            (_gen_id(), uid, name, email, now),
        )

    token = _issue_local_jwt(uid, email, role)
    return jsonify({
        "token": token,
        "user": {"id": uid, "email": email, "role": role, "name": name},
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    expected_role = (data.get("role") or "").strip().lower()

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    if Config.DB_MODE != "local_sqlite":
        return jsonify({"error": "Please sign in via Supabase Auth when connected to live Supabase."}), 400

    user = query_one("SELECT * FROM users WHERE email = ?", (email,))
    if not user:
        return jsonify({"error": "Invalid email or password."}), 401
    if not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8")):
        return jsonify({"error": "Invalid email or password."}), 401

    if expected_role and expected_role in ("student", "consultant", "admin") and user["role"] != expected_role:
        return jsonify({"error": f"This account is registered as '{user['role']}'. Please switch to the {user['role'].title()} Login tab."}), 403

    profile = query_one("SELECT * FROM profiles WHERE user_id = ?", (user["id"],)) or {}
    token = _issue_local_jwt(user["id"], user["email"], user["role"])
    return jsonify({
        "token": token,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "role": user["role"],
            "name": profile.get("name") or email.split("@")[0],
            "target_occupation_id": profile.get("target_occupation_id"),
        },
    })


@auth_bp.get("/me")
@require_auth
def me():
    profile = query_one("SELECT * FROM profiles WHERE user_id = ?", (g.user_id,)) or {}
    wallet = query_one("SELECT balance, currency FROM wallets WHERE user_id = ?", (g.user_id,)) or {"balance": 0, "currency": "INR"}
    streak = query_one("SELECT current_streak, best_streak FROM streaks WHERE user_id = ?", (g.user_id,)) or {"current_streak": 0, "best_streak": 0}
    unread = (query_one("SELECT COUNT(*) as c FROM notifications WHERE user_id = ? AND is_read = 0", (g.user_id,)) or {}).get("c", 0)
    consultant = query_one("SELECT id, status, avatar_url, title FROM consultants WHERE user_id = ?", (g.user_id,)) if g.user_role == "consultant" else None
    return jsonify({
        "user": {
            "id": g.user_id,
            "email": g.user_email,
            "role": g.user_role,
            "name": profile.get("name") or g.user_email.split("@")[0],
            "city": profile.get("city", ""),
            "education": profile.get("education", "UG"),
            "experience_years": profile.get("experience_years", 0),
            "certifications_count": profile.get("certifications_count", 0),
            "interests": profile.get("interests", ""),
            "phone": profile.get("phone", ""),
            "bio": profile.get("bio", ""),
            "target_occupation_id": profile.get("target_occupation_id"),
            "opt_in_leaderboard": bool(profile.get("opt_in_leaderboard", 1)),
        },
        "wallet": wallet,
        "streak": streak,
        "unread_notifications": unread,
        "consultant": consultant,
        "db_mode": Config.DB_MODE,
    })
