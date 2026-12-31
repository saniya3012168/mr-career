"""Authentication middleware supporting BOTH Supabase JWTs and local JWTs."""
from functools import wraps

import jwt
from flask import g, jsonify, request

from config import Config
from db import get_supabase_admin, query_one


def _decode_token(token: str):
    """Decodes either a local HS256 JWT or a live Supabase access token."""
    # 1. Try local JWT first if in local mode
    if Config.DB_MODE == "local_sqlite":
        try:
            payload = jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])
            user_id = payload.get("sub")
            user = query_one("SELECT id, email, role FROM users WHERE id = ?", (user_id,))
            if not user:
                return None
            return {"user_id": user["id"], "email": user["email"], "role": user["role"]}
        except jwt.PyJWTError:
            return None

    # 2. Live Supabase JWT verification (supports both HS256 and ES256 via Auth API)
    if Config.SUPABASE_JWT_SECRET:
        try:
            payload = jwt.decode(
                token,
                Config.SUPABASE_JWT_SECRET,
                algorithms=["HS256"],
                options={"verify_aud": False},
            )
            uid = payload.get("sub")
            prof = query_one("SELECT role, email FROM profiles WHERE user_id = ?", (uid,))
            return {
                "user_id": uid,
                "email": (prof or {}).get("email") or payload.get("email", ""),
                "role": (prof or {}).get("role") or "student",
            }
        except jwt.PyJWTError:
            pass

    sb = get_supabase_admin()
    if sb:
        try:
            res = sb.auth.get_user(token)
            if res and res.user:
                uid = str(res.user.id)
                prof = query_one("SELECT role, email FROM profiles WHERE user_id = ?", (uid,))
                return {
                    "user_id": uid,
                    "email": (prof or {}).get("email") or (res.user.email or ""),
                    "role": (prof or {}).get("role") or "student",
                }
        except Exception:
            return None
    return None


def require_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authentication required. Please log in."}), 401
        token = auth_header.split(" ", 1)[1].strip()
        if not token:
            return jsonify({"error": "Missing bearer token."}), 401
        identity = _decode_token(token)
        if not identity:
            return jsonify({"error": "Invalid or expired session. Please log in again."}), 401
        g.user_id = identity["user_id"]
        g.user_email = identity["email"]
        g.user_role = identity["role"]
        return fn(*args, **kwargs)

    return wrapper


def optional_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        g.user_id = None
        g.user_email = None
        g.user_role = None
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
            identity = _decode_token(token)
            if identity:
                g.user_id = identity["user_id"]
                g.user_email = identity["email"]
                g.user_role = identity["role"]
        return fn(*args, **kwargs)

    return wrapper
