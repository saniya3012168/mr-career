"""Unified database layer for Mr.Career 2.0 (SQLite default + Postgres/Supabase ready).

Exposes clean context-managed helpers:
  - query_all(sql, params) -> list[dict]
  - query_one(sql, params) -> dict | None
  - execute(sql, params) -> int (rowcount or lastrowid via helper)
  - insert_returning_id(sql, params) -> int | str
  - init_schema() -> creates all tables cleanly on SQLite (or checks Postgres)
"""
import json
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import date, datetime

from config import Config

_local = threading.local()


def _json_dumps(value):
    if value is None:
        return "null"
    if isinstance(value, str):
        return value
    return json.dumps(value)


def _now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def _today_iso() -> str:
    return date.today().isoformat()


def _gen_id() -> str:
    return str(uuid.uuid4())


def get_supabase_admin():
    """Returns initialized Supabase service-role client when live Supabase is configured."""
    if not Config.SUPABASE_READY:
        return None
    try:
        from supabase import create_client
        return create_client(Config.SUPABASE_URL, Config.SUPABASE_SERVICE_KEY)
    except Exception:
        return None


def _get_sqlite_conn() -> sqlite3.Connection:
    conn = getattr(_local, "sqlite_conn", None)
    if conn is None:
        conn = sqlite3.connect(Config.SQLITE_PATH, check_same_thread=False, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        _local.sqlite_conn = conn
    return conn


@contextmanager
def get_conn():
    if Config.DB_MODE == "supabase_postgres":
        import psycopg2
        import psycopg2.extras

        conn = psycopg2.connect(Config.DATABASE_URL, cursor_factory=psycopg2.extras.RealDictCursor)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    else:
        conn = _get_sqlite_conn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise


def _adapt_sql(sql: str) -> str:
    """Uses `?` placeholders internally; converts to `%s` when running against Postgres."""
    if Config.DB_MODE == "supabase_postgres":
        return sql.replace("?", "%s")
    return sql


def query_all(sql: str, params=()):
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(_adapt_sql(sql), params)
        rows = cur.fetchall()
        return [dict(r) for r in rows]


def query_one(sql: str, params=()):
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(_adapt_sql(sql), params)
        row = cur.fetchone()
        return dict(row) if row else None


def execute(sql: str, params=()) -> int:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(_adapt_sql(sql), params)
        return cur.rowcount


def execute_insert_id(sql: str, params=()):
    with get_conn() as conn:
        cur = conn.cursor()
        if Config.DB_MODE == "supabase_postgres":
            if "returning" not in sql.lower():
                sql = sql.rstrip().rstrip(";") + " RETURNING id"
            cur.execute(_adapt_sql(sql), params)
            row = cur.fetchone()
            return row["id"] if row else None
        else:
            cur.execute(sql, params)
            return cur.lastrowid


def parse_json(val, default=None):
    if val is None:
        return default
    if isinstance(val, (dict, list)):
        return val
    try:
        return json.loads(val)
    except Exception:
        return default


def init_sqlite_schema():
    """Creates full Mr.Career 2.0 + Consulting Agency schema in local SQLite."""
    if Config.DB_MODE != "local_sqlite":
        return

    schema_sql = """
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student' CHECK(role IN ('student', 'consultant', 'admin')),
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS profiles (
        id TEXT PRIMARY KEY,
        user_id TEXT UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name TEXT NOT NULL DEFAULT '',
        email TEXT NOT NULL DEFAULT '',
        phone TEXT DEFAULT '',
        role TEXT NOT NULL DEFAULT 'student',
        education TEXT DEFAULT 'UG',
        experience_years REAL NOT NULL DEFAULT 0,
        certifications_count INTEGER NOT NULL DEFAULT 0,
        interests TEXT DEFAULT '',
        target_occupation_id INTEGER,
        city TEXT DEFAULT '',
        bio TEXT DEFAULT '',
        opt_in_leaderboard INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS resumes (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        file_name TEXT DEFAULT '',
        file_path TEXT DEFAULT '',
        raw_text TEXT NOT NULL DEFAULT '',
        uploaded_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        category TEXT NOT NULL DEFAULT 'General'
    );

    CREATE TABLE IF NOT EXISTS user_skills (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
        level INTEGER NOT NULL DEFAULT 2,
        source TEXT NOT NULL DEFAULT 'auto',
        verified_level INTEGER NOT NULL DEFAULT 0,
        last_used TEXT,
        UNIQUE(user_id, skill_id)
    );

    CREATE TABLE IF NOT EXISTS occupations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT UNIQUE NOT NULL,
        description TEXT DEFAULT '',
        avg_salary_lpa TEXT DEFAULT '',
        category TEXT DEFAULT 'Engineering'
    );

    CREATE TABLE IF NOT EXISTS occupation_skills (
        occupation_id INTEGER NOT NULL REFERENCES occupations(id) ON DELETE CASCADE,
        skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
        weight REAL NOT NULL DEFAULT 1.0,
        required_level INTEGER NOT NULL DEFAULT 3,
        PRIMARY KEY(occupation_id, skill_id)
    );

    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        company TEXT NOT NULL,
        location TEXT NOT NULL,
        experience_level TEXT DEFAULT 'Fresher / 0-2 yrs',
        salary_range TEXT DEFAULT '',
        description TEXT DEFAULT '',
        apply_url TEXT DEFAULT '#',
        posted_at TEXT
    );

    CREATE TABLE IF NOT EXISTS job_skills (
        job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
        skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
        PRIMARY KEY(job_id, skill_id)
    );

    CREATE TABLE IF NOT EXISTS learning_resources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
        title TEXT NOT NULL,
        provider TEXT NOT NULL,
        url TEXT NOT NULL,
        duration TEXT DEFAULT '',
        level TEXT DEFAULT 'Beginner'
    );

    CREATE TABLE IF NOT EXISTS recommendations (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        type TEXT NOT NULL,
        payload TEXT NOT NULL DEFAULT '{}',
        score REAL DEFAULT 0,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS coach_messages (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS score_history (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        total REAL NOT NULL,
        breakdown_json TEXT NOT NULL DEFAULT '{}',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS quiz_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
        question TEXT NOT NULL,
        options_json TEXT NOT NULL,
        correct_index INTEGER NOT NULL,
        explanation TEXT DEFAULT '',
        difficulty TEXT DEFAULT 'medium'
    );

    CREATE TABLE IF NOT EXISTS quiz_attempts (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
        score_pct REAL NOT NULL DEFAULT 0,
        passed INTEGER NOT NULL DEFAULT 0,
        duration_sec INTEGER NOT NULL DEFAULT 0,
        answers_json TEXT DEFAULT '[]',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS coding_problems (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        statement TEXT NOT NULL,
        constraints_text TEXT DEFAULT '',
        difficulty TEXT NOT NULL,
        skill_id INTEGER REFERENCES skills(id) ON DELETE SET NULL,
        starter_code_json TEXT NOT NULL DEFAULT '{}',
        examples_json TEXT NOT NULL DEFAULT '[]',
        function_name TEXT DEFAULT 'solve',
        time_limit_ms INTEGER NOT NULL DEFAULT 5000
    );

    CREATE TABLE IF NOT EXISTS test_cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        problem_id INTEGER NOT NULL REFERENCES coding_problems(id) ON DELETE CASCADE,
        input TEXT NOT NULL,
        expected_output TEXT NOT NULL,
        is_hidden INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS code_submissions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        problem_id INTEGER NOT NULL REFERENCES coding_problems(id) ON DELETE CASCADE,
        language TEXT NOT NULL,
        code TEXT NOT NULL,
        status TEXT NOT NULL,
        passed INTEGER NOT NULL DEFAULT 0,
        total INTEGER NOT NULL DEFAULT 0,
        runtime_ms INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS question_bank (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        skill_id INTEGER REFERENCES skills(id) ON DELETE SET NULL,
        type TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        question TEXT NOT NULL,
        ideal_points_json TEXT NOT NULL DEFAULT '[]'
    );

    CREATE TABLE IF NOT EXISTS interview_sessions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        occupation_id INTEGER REFERENCES occupations(id) ON DELETE SET NULL,
        mode TEXT NOT NULL DEFAULT 'mixed',
        pressure TEXT NOT NULL DEFAULT 'friendly_hr',
        is_panel INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'active',
        total_questions INTEGER NOT NULL DEFAULT 5,
        total_score REAL DEFAULT 0,
        plan_json TEXT DEFAULT '[]',
        started_at TEXT NOT NULL,
        ended_at TEXT
    );

    CREATE TABLE IF NOT EXISTS interview_turns (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        turn_order INTEGER NOT NULL DEFAULT 1,
        interviewer_role TEXT DEFAULT 'AI Interviewer',
        question TEXT NOT NULL,
        answer_text TEXT NOT NULL DEFAULT '',
        skill_id INTEGER REFERENCES skills(id) ON DELETE SET NULL,
        relevance REAL DEFAULT 0,
        depth REAL DEFAULT 0,
        clarity REAL DEFAULT 0,
        structure REAL DEFAULT 0,
        tip TEXT DEFAULT '',
        filler_count INTEGER NOT NULL DEFAULT 0,
        is_followup INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS eval_cache (
        cache_key TEXT PRIMARY KEY,
        result_json TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS batches (
        id TEXT PRIMARY KEY,
        admin_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        name TEXT NOT NULL,
        department TEXT DEFAULT 'Computer Science',
        join_code TEXT UNIQUE NOT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS batch_members (
        batch_id TEXT NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
        student_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        share_scores INTEGER NOT NULL DEFAULT 1,
        joined_at TEXT NOT NULL,
        PRIMARY KEY(batch_id, student_id)
    );

    CREATE TABLE IF NOT EXISTS badges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        description TEXT DEFAULT '',
        icon TEXT DEFAULT 'award',
        rule TEXT DEFAULT ''
    );

    CREATE TABLE IF NOT EXISTS user_badges (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        badge_id INTEGER NOT NULL REFERENCES badges(id) ON DELETE CASCADE,
        earned_at TEXT NOT NULL,
        UNIQUE(user_id, badge_id)
    );

    CREATE TABLE IF NOT EXISTS daily_challenges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        challenge_date TEXT UNIQUE NOT NULL,
        quiz_question_id INTEGER REFERENCES quiz_questions(id),
        problem_id INTEGER REFERENCES coding_problems(id)
    );

    CREATE TABLE IF NOT EXISTS daily_completions (
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        challenge_date TEXT NOT NULL,
        mcq_done INTEGER NOT NULL DEFAULT 0,
        code_done INTEGER NOT NULL DEFAULT 0,
        completed_at TEXT,
        PRIMARY KEY(user_id, challenge_date)
    );

    CREATE TABLE IF NOT EXISTS streaks (
        user_id TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
        current_streak INTEGER NOT NULL DEFAULT 0,
        best_streak INTEGER NOT NULL DEFAULT 0,
        last_date TEXT
    );

    CREATE TABLE IF NOT EXISTS skill_trends (
        skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
        month TEXT NOT NULL,
        job_count INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(skill_id, month)
    );

    CREATE TABLE IF NOT EXISTS consultants (
        id TEXT PRIMARY KEY,
        user_id TEXT UNIQUE REFERENCES users(id) ON DELETE SET NULL,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        avatar_url TEXT DEFAULT '',
        bio TEXT DEFAULT '',
        specializations_json TEXT NOT NULL DEFAULT '[]',
        languages_json TEXT NOT NULL DEFAULT '["English","Hindi"]',
        modes_json TEXT NOT NULL DEFAULT '["chat","audio","video"]',
        experience_years REAL NOT NULL DEFAULT 5,
        rate_per_min INTEGER NOT NULL DEFAULT 25,
        slot_price_15m INTEGER NOT NULL DEFAULT 299,
        slot_price_30m INTEGER NOT NULL DEFAULT 499,
        slot_price_60m INTEGER NOT NULL DEFAULT 899,
        commission_pct REAL NOT NULL DEFAULT 20.0,
        status TEXT NOT NULL DEFAULT 'online',
        rating_avg REAL NOT NULL DEFAULT 4.8,
        reviews_count INTEGER NOT NULL DEFAULT 0,
        total_sessions INTEGER NOT NULL DEFAULT 0,
        is_verified INTEGER NOT NULL DEFAULT 1,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS consultant_availability (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        consultant_id TEXT NOT NULL REFERENCES consultants(id) ON DELETE CASCADE,
        day_of_week INTEGER NOT NULL,
        start_time TEXT NOT NULL,
        end_time TEXT NOT NULL,
        is_available INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS wallets (
        user_id TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
        balance INTEGER NOT NULL DEFAULT 0,
        currency TEXT NOT NULL DEFAULT 'INR',
        updated_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS wallet_transactions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        type TEXT NOT NULL,
        amount INTEGER NOT NULL,
        description TEXT NOT NULL,
        reference_id TEXT DEFAULT '',
        payment_gateway TEXT DEFAULT 'wallet_sim',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS appointments (
        id TEXT PRIMARY KEY,
        student_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        consultant_id TEXT NOT NULL REFERENCES consultants(id) ON DELETE CASCADE,
        booking_type TEXT NOT NULL,
        mode TEXT NOT NULL,
        scheduled_at TEXT,
        duration_min INTEGER NOT NULL DEFAULT 30,
        rate_per_min INTEGER NOT NULL DEFAULT 0,
        amount INTEGER NOT NULL DEFAULT 0,
        agency_fee INTEGER NOT NULL DEFAULT 0,
        status TEXT NOT NULL DEFAULT 'confirmed',
        topic TEXT DEFAULT '',
        career_brief_json TEXT NOT NULL DEFAULT '{}',
        consultant_notes TEXT DEFAULT '',
        room_code TEXT DEFAULT '',
        billed_minutes INTEGER NOT NULL DEFAULT 0,
        started_at TEXT,
        ended_at TEXT,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS consultation_messages (
        id TEXT PRIMARY KEY,
        appointment_id TEXT NOT NULL REFERENCES appointments(id) ON DELETE CASCADE,
        sender_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        sender_role TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS consultant_reviews (
        id TEXT PRIMARY KEY,
        appointment_id TEXT UNIQUE NOT NULL REFERENCES appointments(id) ON DELETE CASCADE,
        student_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        consultant_id TEXT NOT NULL REFERENCES consultants(id) ON DELETE CASCADE,
        rating INTEGER NOT NULL,
        comment TEXT DEFAULT '',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS notifications (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        title TEXT NOT NULL,
        body TEXT DEFAULT '',
        type TEXT DEFAULT 'info',
        is_read INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """

    with get_conn() as conn:
        conn.executescript(schema_sql)
