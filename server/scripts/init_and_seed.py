"""Initializes local SQLite schema and seeds all master data + demo accounts idempotently."""
import json
import os
import sys
from datetime import date, datetime, timedelta

import bcrypt

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import Config
from db import (
    _gen_id,
    _now_iso,
    execute,
    execute_insert_id,
    init_sqlite_schema,
    query_all,
    query_one,
)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _load(name):
    with open(os.path.join(DATA_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


def _hash(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _ensure_user(email: str, password: str, role: str, name: str, city="Bengaluru",
                 education="UG", experience_years=1.0, certs=2, interests="", phone="") -> str:
    existing = query_one("SELECT id FROM users WHERE email = ?", (email,))
    if existing:
        return existing["id"]
    uid = _gen_id()
    now = _now_iso()
    execute(
        "INSERT INTO users (id, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
        (uid, email, _hash(password), role, now),
    )
    execute(
        """INSERT INTO profiles
           (id, user_id, name, email, phone, role, education, experience_years,
            certifications_count, interests, city, bio, opt_in_leaderboard, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)""",
        (
            _gen_id(), uid, name, email, phone, role, education, experience_years,
            certs, interests, city,
            f"{role.title()} account on Mr.Career 2.0",
            now, now,
        ),
    )
    execute(
        "INSERT OR IGNORE INTO wallets (user_id, balance, currency, updated_at) VALUES (?, ?, 'INR', ?)",
        (uid, 2500 if role == "student" else 0, now),
    )
    if role == "student":
        execute(
            "INSERT OR IGNORE INTO wallet_transactions (id, user_id, type, amount, description, reference_id, payment_gateway, created_at) VALUES (?, ?, 'credit', 2500, 'Welcome Starter Wallet Credit', 'WELCOME2500', 'promo', ?)",
            (_gen_id(), uid, now),
        )
    return uid


def seed_all():
    init_sqlite_schema()
    print(f"[seed] Mode: {Config.DB_MODE} | Path: {Config.SQLITE_PATH}")

    # 1. Skills
    skills_data = _load("skills.json")
    for s in skills_data:
        execute("INSERT OR IGNORE INTO skills (name, category) VALUES (?, ?)", (s["name"], s["category"]))
    skill_map = {r["name"]: r["id"] for r in query_all("SELECT id, name FROM skills")}

    # 2. Occupations
    occs_data = _load("occupations.json")
    for o in occs_data:
        row = query_one("SELECT id FROM occupations WHERE title = ?", (o["title"],))
        if not row:
            oid = execute_insert_id(
                "INSERT INTO occupations (title, description, avg_salary_lpa, category) VALUES (?, ?, ?, ?)",
                (o["title"], o["description"], o["avg_salary_lpa"], o["category"]),
            )
        else:
            oid = row["id"]
        for req in o["required_skills"]:
            sid = skill_map.get(req["skill"])
            if sid:
                execute(
                    "INSERT OR IGNORE INTO occupation_skills (occupation_id, skill_id, weight, required_level) VALUES (?, ?, ?, ?)",
                    (oid, sid, req["weight"], req["required_level"]),
                )
    occ_map = {r["title"]: r["id"] for r in query_all("SELECT id, title FROM occupations")}

    # 3. Jobs
    if (query_one("SELECT COUNT(*) as c FROM jobs") or {}).get("c", 0) == 0:
        now = _now_iso()
        for j in _load("sample_jobs.json"):
            jid = execute_insert_id(
                """INSERT INTO jobs (title, company, location, experience_level, salary_range, description, apply_url, posted_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (j["title"], j["company"], j["location"], j["experience_level"], j["salary_range"], j["description"], j["apply_url"], now),
            )
            for sn in j["required_skills"]:
                sid = skill_map.get(sn)
                if sid:
                    execute("INSERT OR IGNORE INTO job_skills (job_id, skill_id) VALUES (?, ?)", (jid, sid))

    # 4. Learning resources
    if (query_one("SELECT COUNT(*) as c FROM learning_resources") or {}).get("c", 0) == 0:
        for lr in _load("learning_resources.json"):
            sid = skill_map.get(lr["skill"])
            if sid:
                execute(
                    "INSERT INTO learning_resources (skill_id, title, provider, url, duration, level) VALUES (?, ?, ?, ?, ?, ?)",
                    (sid, lr["title"], lr["provider"], lr["url"], lr["duration"], lr["level"]),
                )

    # 5. Question bank (150 interview questions)
    if (query_one("SELECT COUNT(*) as c FROM question_bank") or {}).get("c", 0) == 0:
        for q in _load("question_bank.json"):
            sid = skill_map.get(q["skill"])
            execute(
                "INSERT INTO question_bank (skill_id, type, difficulty, question, ideal_points_json) VALUES (?, ?, ?, ?, ?)",
                (sid, q["type"], q["difficulty"], q["question"], json.dumps(q["ideal_points"])),
            )

    # 6. Quiz questions (100 MCQs)
    if (query_one("SELECT COUNT(*) as c FROM quiz_questions") or {}).get("c", 0) == 0:
        for q in _load("quiz_questions.json"):
            sid = skill_map.get(q["skill"])
            if sid:
                execute(
                    "INSERT INTO quiz_questions (skill_id, question, options_json, correct_index, explanation, difficulty) VALUES (?, ?, ?, ?, ?, ?)",
                    (sid, q["question"], json.dumps(q["options"]), q["correct_index"], q["explanation"], q["difficulty"]),
                )

    # 7. Coding problems (15 problems with sample + hidden test cases)
    if (query_one("SELECT COUNT(*) as c FROM coding_problems") or {}).get("c", 0) == 0:
        for p in _load("coding_problems.json"):
            sid = skill_map.get(p["skill"])
            pid = execute_insert_id(
                """INSERT INTO coding_problems
                   (title, statement, constraints_text, difficulty, skill_id, starter_code_json, examples_json, function_name, time_limit_ms)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, 5000)""",
                (
                    p["title"], p["statement"], p["constraints"], p["difficulty"], sid,
                    json.dumps(p["starter_code"]), json.dumps(p["examples"]), p["function_name"],
                ),
            )
            for inp, exp, hidden in p["test_cases"]:
                execute(
                    "INSERT INTO test_cases (problem_id, input, expected_output, is_hidden) VALUES (?, ?, ?, ?)",
                    (pid, json.dumps(inp), json.dumps(exp), 1 if hidden else 0),
                )

    # 8. Badges
    badges = [
        ("first_resume", "Resume Ready", "Uploaded & parsed your first resume", "file-text", "Upload 1 resume"),
        ("first_quiz", "Verified Thinker", "Passed your first Skill Verification Quiz", "check-circle", "Pass 1 quiz (70%+)"),
        ("five_quizzes", "Quiz Champion", "Passed 5 Skill Verification Quizzes", "award", "Pass 5 quizzes"),
        ("first_code", "Code Verified", "Solved your first Coding Arena challenge", "code", "Pass all hidden tests on 1 problem"),
        ("first_interview", "Interview Brave", "Completed your first Avatar Mock Interview", "mic", "Complete 1 interview"),
        ("streak_7", "Unstoppable 7", "Maintained a 7-day learning streak", "flame", "7-day streak"),
        ("score_600", "Career Elite 600+", "Reached a verified Skill Score of 600+/900", "trophy", "Skill Score >= 600"),
        ("first_consult", "Mentored Pro", "Completed a 1:1 session with a career consultant", "users", "Complete 1 consultation"),
    ]
    for code, name, desc, icon, rule in badges:
        execute(
            "INSERT OR IGNORE INTO badges (code, name, description, icon, rule) VALUES (?, ?, ?, ?, ?)",
            (code, name, desc, icon, rule),
        )

    # 9. Skill Trends (last 4 months for Market Pulse F12)
    if (query_one("SELECT COUNT(*) as c FROM skill_trends") or {}).get("c", 0) == 0:
        today = date.today()
        months = [(today - timedelta(days=30 * m)).strftime("%Y-%m") for m in [3, 2, 1, 0]]
        hot_skills = {"Python": 420, "LLMs": 310, "RAG": 215, "React": 380, "SQL": 410, "Docker": 290,
                      "Kubernetes": 220, "AWS": 340, "TypeScript": 270, "FastAPI": 190, "System Design": 260}
        for sname, sid in skill_map.items():
            base = hot_skills.get(sname, 80 + (sid % 90))
            growth = 1.18 if sname in ("LLMs", "RAG", "Prompt Engineering", "FastAPI", "TypeScript", "Kubernetes") else (0.94 if sname in ("PHP", "jQuery") else 1.06)
            for idx, m in enumerate(months):
                val = int(base * (growth ** idx))
                execute("INSERT OR IGNORE INTO skill_trends (skill_id, month, job_count) VALUES (?, ?, ?)", (sid, m, val))

    # 10. Demo Accounts: Admin, Consultant, Students
    admin_id = _ensure_user(
        "admin@mrcareer.in", "Admin@123", "admin", "Siddharth Kapoor",
        city="Bengaluru", education="PG", experience_years=14, certs=5,
        interests="Agency Operations, Talent Strategy", phone="+91 98200 11223",
    )

    # 11. Consultants (6 with real generated portraits)
    consultants_data = _load("consultants.json")
    consultant_ids = {}
    for c in consultants_data:
        existing_c = query_one("SELECT id FROM consultants WHERE email = ?", (c["email"],))
        if existing_c:
            consultant_ids[c["email"]] = existing_c["id"]
            continue
        # Create consultant login user (demo password Consult@123)
        cuid = _ensure_user(
            c["email"], "Consult@123", "consultant", c["name"],
            city="Bengaluru", education="PG", experience_years=c["experience_years"],
            certs=4, interests=", ".join(c["specializations"]), phone="+91 98450 33445",
        )
        cid = _gen_id()
        execute(
            """INSERT INTO consultants
               (id, user_id, name, email, title, avatar_url, bio, specializations_json,
                languages_json, modes_json, experience_years, rate_per_min,
                slot_price_15m, slot_price_30m, slot_price_60m, commission_pct,
                status, rating_avg, reviews_count, total_sessions, is_verified, is_active, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, ?)""",
            (
                cid, cuid, c["name"], c["email"], c["title"], c["avatar_url"], c["bio"],
                json.dumps(c["specializations"]), json.dumps(c["languages"]), json.dumps(c["modes"]),
                c["experience_years"], c["rate_per_min"],
                c["slot_price_15m"], c["slot_price_30m"], c["slot_price_60m"], c["commission_pct"],
                c["status"], c["rating_avg"], c["reviews_count"], c["total_sessions"], _now_iso(),
            ),
        )
        consultant_ids[c["email"]] = cid
        # Mon–Sat availability slots
        for dow in range(6):
            execute(
                "INSERT INTO consultant_availability (consultant_id, day_of_week, start_time, end_time, is_available) VALUES (?, ?, '10:00', '13:00', 1)",
                (cid, dow),
            )
            execute(
                "INSERT INTO consultant_availability (consultant_id, day_of_week, start_time, end_time, is_available) VALUES (?, ?, '15:00', '20:00', 1)",
                (cid, dow),
            )

    # 12. Primary Demo Student + 5 peers for rich analytics / leaderboard / batch
    primary_student_id = _ensure_user(
        "aarav@student.in", "Student@123", "student", "Aarav Sharma",
        city="Pune", education="UG", experience_years=1.5, certs=3,
        interests="Backend Engineering, AI / GenAI, Cloud", phone="+91 98111 22334",
    )
    target_occ = occ_map.get("Backend Developer") or 1
    execute("UPDATE profiles SET target_occupation_id = ? WHERE user_id = ? AND target_occupation_id IS NULL", (target_occ, primary_student_id))

    # Give Aarav realistic skills, score history, quiz, resume, interview, streak, badges
    if (query_one("SELECT COUNT(*) as c FROM user_skills WHERE user_id = ?", (primary_student_id,)) or {}).get("c", 0) == 0:
        demo_skills = [
            ("Python", 4, 2, 10), ("SQL", 4, 1, 20), ("Flask", 3, 1, 35),
            ("REST APIs", 4, 2, 15), ("PostgreSQL", 3, 0, 50), ("Git", 4, 1, 5),
            ("JavaScript", 3, 0, 120), ("React", 3, 0, 180), ("Problem Solving", 4, 0, 2),
        ]
        for sn, lvl, vlvl, days_ago in demo_skills:
            sid = skill_map.get(sn)
            if sid:
                lu = (date.today() - timedelta(days=days_ago)).isoformat()
                execute(
                    "INSERT OR IGNORE INTO user_skills (id, user_id, skill_id, level, source, verified_level, last_used) VALUES (?, ?, ?, ?, 'resume', ?, ?)",
                    (_gen_id(), primary_student_id, sid, lvl, vlvl, lu),
                )
        # Sample resume
        execute(
            "INSERT INTO resumes (id, user_id, file_name, file_path, raw_text, uploaded_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                _gen_id(), primary_student_id, "Aarav_Sharma_Resume.pdf", "local/aarav_resume.pdf",
                "Aarav Sharma — Final Year B.Tech Computer Engineering, Pune.\nSkills: Python, Flask, REST APIs, SQL, PostgreSQL, JavaScript, React, Git, Problem Solving.\nProjects: Built a RESTful e-commerce API using Flask and PostgreSQL serving 1,200 test users; built a React analytics dashboard with JWT auth.\nExperience: 6-month Backend Intern + freelance Python automation projects (1.5 years total).\nCertifications: AWS Cloud Practitioner Essentials, Meta Backend Developer, SQL Intermediate.",
                _now_iso(),
            ),
        )
        # Sample score history progression
        for days_back, total in [(28, 342), (21, 418), (14, 486), (7, 535), (1, 582)]:
            ts = (datetime.utcnow() - timedelta(days=days_back)).replace(microsecond=0).isoformat() + "Z"
            bd = {"skill_match": 210, "verified_skills": round((total - 320) * 0.6), "interview": 96 if days_back < 10 else 0, "experience": 30, "education": 45, "certifications": 24, "interview_locked": days_back >= 10}
            execute(
                "INSERT INTO score_history (id, user_id, total, breakdown_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (_gen_id(), primary_student_id, total, json.dumps(bd), ts),
            )
        # Sample streak & badges
        execute(
            "INSERT OR IGNORE INTO streaks (user_id, current_streak, best_streak, last_date) VALUES (?, 5, 8, ?)",
            (primary_student_id, date.today().isoformat()),
        )
        for bcode in ["first_resume", "first_quiz", "first_code"]:
            b = query_one("SELECT id FROM badges WHERE code = ?", (bcode,))
            if b:
                execute(
                    "INSERT OR IGNORE INTO user_badges (id, user_id, badge_id, earned_at) VALUES (?, ?, ?, ?)",
                    (_gen_id(), primary_student_id, b["id"], _now_iso()),
                )

    # Seed peer students for Agency Dashboard & Batch F9
    peer_specs = [
        ("diya@student.in", "Diya Patel", "Mumbai", "UG", 2.0, 4, "Data Scientist", 678, ["Python", "SQL", "Pandas", "Machine Learning", "Statistics", "scikit-learn"]),
        ("kabir@student.in", "Kabir Verma", "Delhi NCR", "PG", 2.5, 4, "AI / GenAI Engineer", 724, ["Python", "LLMs", "RAG", "FastAPI", "NLP", "Docker"]),
        ("ananya@student.in", "Ananya Reddy", "Hyderabad", "UG", 0.5, 2, "Frontend Developer", 495, ["HTML", "CSS", "JavaScript", "React", "Tailwind CSS", "Git"]),
        ("vihaan@student.in", "Vihaan Joshi", "Pune", "UG", 0.0, 1, "Full Stack Developer", 358, ["JavaScript", "HTML", "CSS", "SQL"]),
        ("ishita@student.in", "Ishita Bose", "Bengaluru", "UG", 1.0, 3, "Cloud / DevOps Engineer", 542, ["Linux", "Docker", "AWS", "Git", "CI/CD"]),
    ]
    peer_ids = [primary_student_id]
    for email, name, city, edu, exp, certs, role_name, score_val, sk_list in peer_specs:
        pid = _ensure_user(email, "Student@123", "student", name, city=city, education=edu, experience_years=exp, certs=certs)
        peer_ids.append(pid)
        oid = occ_map.get(role_name)
        if oid:
            execute("UPDATE profiles SET target_occupation_id = ? WHERE user_id = ?", (oid, pid))
        if (query_one("SELECT COUNT(*) as c FROM user_skills WHERE user_id = ?", (pid,)) or {}).get("c", 0) == 0:
            for sn in sk_list:
                sid = skill_map.get(sn)
                if sid:
                    execute(
                        "INSERT OR IGNORE INTO user_skills (id, user_id, skill_id, level, source, verified_level, last_used) VALUES (?, ?, ?, 3, 'resume', ?, ?)",
                        (_gen_id(), pid, sid, 2 if score_val > 600 else (1 if score_val > 480 else 0), date.today().isoformat()),
                    )
            execute(
                "INSERT INTO score_history (id, user_id, total, breakdown_json, created_at) VALUES (?, ?, ?, ?, ?)",
                (_gen_id(), pid, score_val, json.dumps({"skill_match": round(score_val * 0.4), "verified_skills": round(score_val * 0.25), "interview": round(score_val * 0.15), "experience": int(min(exp / 5, 1) * 100), "education": 60 if edu == "PG" else 45, "certifications": int(min(certs / 5, 1) * 40)}), _now_iso()),
            )

    # 13. Seed a Placement Batch (F9)
    if (query_one("SELECT COUNT(*) as c FROM batches") or {}).get("c", 0) == 0:
        bid = _gen_id()
        execute(
            "INSERT INTO batches (id, admin_id, name, department, join_code, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (bid, admin_id, "BE Final Year — Placement Cohort 2027", "Computer Engineering", "MRC2027", _now_iso()),
        )
        for sid in peer_ids:
            execute("INSERT OR IGNORE INTO batch_members (batch_id, student_id, share_scores, joined_at) VALUES (?, ?, 1, ?)", (bid, sid, _now_iso()))

    # 14. Seed sample Appointments & Reviews for rich Consultant & Admin dashboards
    if (query_one("SELECT COUNT(*) as c FROM appointments") or {}).get("c", 0) == 0:
        priya_cid = consultant_ids.get("priya@mrcareer.in")
        arjun_cid = consultant_ids.get("arjun@mrcareer.in")
        meera_cid = consultant_ids.get("meera@mrcareer.in")
        if priya_cid and arjun_cid and meera_cid:
            # Upcoming confirmed scheduled appointment for Aarav with Priya
            apt1 = _gen_id()
            sched = (datetime.utcnow() + timedelta(days=1, hours=3)).replace(minute=0, second=0, microsecond=0).isoformat() + "Z"
            brief = {"student_name": "Aarav Sharma", "target_role": "Backend Developer", "skill_score": 582, "top_gaps": ["Docker", "Redis", "System Design"]}
            execute(
                """INSERT INTO appointments
                   (id, student_id, consultant_id, booking_type, mode, scheduled_at, duration_min,
                    rate_per_min, amount, agency_fee, status, topic, career_brief_json, room_code, created_at)
                   VALUES (?, ?, ?, 'scheduled', 'video', ?, 30, 0, 599, 120, 'confirmed',
                           'System Design & Docker roadmap review', ?, 'MRC-LIVE-101', ?)""",
                (apt1, primary_student_id, priya_cid, sched, json.dumps(brief), _now_iso()),
            )
            execute(
                "INSERT INTO consultation_messages (id, appointment_id, sender_id, sender_role, message, created_at) VALUES (?, ?, ?, 'consultant', ?, ?)",
                (_gen_id(), apt1, query_one("SELECT user_id FROM consultants WHERE id = ?", (priya_cid,))["user_id"],
                 "Hi Aarav! I reviewed your Skill Score brief (582/900). Excited to walk through Docker & System Design prep in our session!", _now_iso()),
            )
            # Completed session with Arjun + review
            apt2 = _gen_id()
            done_ts = (datetime.utcnow() - timedelta(days=5)).replace(microsecond=0).isoformat() + "Z"
            execute(
                """INSERT INTO appointments
                   (id, student_id, consultant_id, booking_type, mode, scheduled_at, duration_min,
                    rate_per_min, amount, agency_fee, status, topic, career_brief_json, consultant_notes,
                    room_code, billed_minutes, started_at, ended_at, created_at)
                   VALUES (?, ?, ?, 'instant', 'chat', ?, 18, 45, 810, 178, 'completed',
                           'Transitioning from Backend to GenAI Engineer', ?,
                           'Action plan: 1) Build 1 FastAPI + RAG portfolio app 2) Pass Docker quiz 3) Practice STAR answers.',
                           'MRC-CHAT-092', 18, ?, ?, ?)""",
                (apt2, peer_ids[1], arjun_cid, done_ts, json.dumps({"student_name": "Diya Patel", "target_role": "Data Scientist", "skill_score": 678, "top_gaps": ["Deep Learning", "LLMs"]}), done_ts, done_ts, done_ts),
            )
            execute(
                "INSERT INTO consultant_reviews (id, appointment_id, student_id, consultant_id, rating, comment, created_at) VALUES (?, ?, ?, ?, 5, ?, ?)",
                (_gen_id(), apt2, peer_ids[1], arjun_cid, "Super clear roadmap! Saved me months of guesswork on RAG projects.", done_ts),
            )
            # Another completed session for Meera
            apt3 = _gen_id()
            execute(
                """INSERT INTO appointments
                   (id, student_id, consultant_id, booking_type, mode, scheduled_at, duration_min,
                    rate_per_min, amount, agency_fee, status, topic, career_brief_json, consultant_notes,
                    room_code, billed_minutes, started_at, ended_at, created_at)
                   VALUES (?, ?, ?, 'scheduled', 'audio', ?, 30, 0, 499, 90, 'completed',
                           'Final HR round & CTC negotiation strategy', ?,
                           'Practiced salary anchor and STAR storytelling for leadership questions.',
                           'MRC-AUD-077', 30, ?, ?, ?)""",
                (apt3, peer_ids[2], meera_cid, done_ts, json.dumps({"student_name": "Kabir Verma", "target_role": "AI / GenAI Engineer", "skill_score": 724, "top_gaps": ["Kubernetes"]}), done_ts, done_ts, done_ts),
            )

    # 15. Sample notification for Aarav
    if (query_one("SELECT COUNT(*) as c FROM notifications WHERE user_id = ?", (primary_student_id,)) or {}).get("c", 0) == 0:
        execute(
            "INSERT INTO notifications (id, user_id, title, body, type, is_read, created_at) VALUES (?, ?, ?, ?, 'booking', 0, ?)",
            (_gen_id(), primary_student_id, "Upcoming Session with Priya Nair", "Your 30-min video consultation on System Design & Docker is confirmed.", _now_iso()),
        )

    counts = {
        tbl: (query_one(f"SELECT COUNT(*) as c FROM {tbl}") or {}).get("c", 0)
        for tbl in ["users", "skills", "occupations", "jobs", "learning_resources", "question_bank", "quiz_questions", "coding_problems", "consultants", "appointments", "batches"]
    }
    print("[seed] Done! Row counts:", counts)


if __name__ == "__main__":
    seed_all()
