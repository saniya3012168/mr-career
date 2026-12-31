"""Centralized configuration for Mr.Career 2.0 + Consulting Agency.

Automatically detects whether live Supabase credentials are configured.
If placeholders/incomplete credentials are present, gracefully falls back
to local SQLite (`server/mrcareer.db`) so the app runs end-to-end immediately
and switches seamlessly to Supabase once valid keys are provided.
"""
import os
from dotenv import load_dotenv

load_dotenv()


def _is_valid_postgres_url(url: str) -> bool:
    u = (url or "").strip()
    return (
        u.startswith(("postgresql://", "postgres://"))
        and "YOUR_PASSWORD" not in u
        and "your-project-ref" not in u
        and "@" in u
    )


def _is_valid_secret_key(key: str) -> bool:
    k = (key or "").strip()
    return bool(
        (k.startswith("sb_secret_") and len(k) > 25 and "your_service" not in k)
        or (k.startswith("eyJ") and len(k) > 80)
    )


def _is_valid_supabase_url(url: str) -> bool:
    u = (url or "").strip()
    return u.startswith("https://") and "supabase.co" in u and "your-project-ref" not in u


class Config:
    ENV = os.getenv("FLASK_ENV", "development")
    PORT = int(os.getenv("PORT", "8000"))
    JWT_SECRET = os.getenv("JWT_SECRET", "mrcareer-local-dev-secret-change-in-prod-2026")
    JWT_EXPIRY_HOURS = 24
    if ENV != "development" and (len(JWT_SECRET) < 32 or "change" in JWT_SECRET):
        raise RuntimeError("Set a strong JWT_SECRET (32+ characters) before running in production.")

    FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "*")

    SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip()
    SUPABASE_SERVICE_KEY = (os.getenv("SUPABASE_SECRET_KEY") or os.getenv("SUPABASE_SERVICE_KEY") or "").strip()
    SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET", "").strip()
    DATABASE_URL = (
        os.getenv("SUPABASE_DB_URI_V2")
        or os.getenv("SUPABASE_DB_URI")
        or os.getenv("DATABASE_URL")
        or ""
    ).strip()

    SUPABASE_READY = (
        _is_valid_supabase_url(SUPABASE_URL)
        and _is_valid_secret_key(SUPABASE_SERVICE_KEY)
        and _is_valid_postgres_url(DATABASE_URL)
    )
    DB_MODE = "supabase_postgres" if SUPABASE_READY else "local_sqlite"

    SQLITE_PATH = os.getenv(
        "SQLITE_PATH",
        os.path.join(os.path.dirname(__file__), "mrcareer.db"),
    )
    UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
    MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB limit

    # Optional external APIs (fallback works without any keys)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    JUDGE0_URL = os.getenv("JUDGE0_URL", "").strip().rstrip("/")
    JUDGE0_KEY = os.getenv("JUDGE0_KEY", "").strip()
    JUDGE0_ENABLED = bool(JUDGE0_URL and JUDGE0_KEY)

    RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID", "").strip()
    RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET", "").strip()

    # Credit & Cost Control Caps (per PDF Section 10)
    DAILY_COACH_LIMIT = 10
    DAILY_INTERVIEW_LIMIT = 3
    HOURLY_CODE_RUN_LIMIT = 30
    DAILY_JUDGE0_LIMIT = 20
    MAX_ANSWER_CHARS = 1200
    MAX_EVAL_TOKENS = 300
