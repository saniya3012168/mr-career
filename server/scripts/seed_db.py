"""Seeds a live Supabase PostgreSQL database using DATABASE_URL after running SQL migrations 001-005."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import Config

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _load(name):
    with open(os.path.join(DATA_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


def run_supabase_seed():
    if not Config.SUPABASE_READY:
        print("ERROR: Live Supabase env vars (SUPABASE_URL, SUPABASE_SERVICE_KEY, DATABASE_URL) are not configured yet.")
        print("Run `python3 server/scripts/init_and_seed.py` for local SQLite mode instead.")
        sys.exit(1)

    import psycopg2
    conn = psycopg2.connect(Config.DATABASE_URL)
    cur = conn.cursor()

    # Skills
    for s in _load("skills.json"):
        cur.execute("INSERT INTO public.skills (name, category) VALUES (%s, %s) ON CONFLICT (name) DO NOTHING", (s["name"], s["category"]))
    cur.execute("SELECT id, name FROM public.skills")
    skill_map = {name: sid for sid, name in cur.fetchall()}

    # Occupations
    for o in _load("occupations.json"):
        cur.execute(
            "INSERT INTO public.occupations (title, description, avg_salary_lpa, category) VALUES (%s, %s, %s, %s) ON CONFLICT (title) DO NOTHING",
            (o["title"], o["description"], o["avg_salary_lpa"], o["category"]),
        )
        cur.execute("SELECT id FROM public.occupations WHERE title = %s", (o["title"],))
        oid = cur.fetchone()[0]
        for req in o["required_skills"]:
            sid = skill_map.get(req["skill"])
            if sid:
                cur.execute(
                    "INSERT INTO public.occupation_skills (occupation_id, skill_id, weight, required_level) VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                    (oid, sid, req["weight"], req["required_level"]),
                )

    # Jobs, resources, questions, quizzes, coding problems
    cur.execute("SELECT COUNT(*) FROM public.jobs")
    if cur.fetchone()[0] == 0:
        for j in _load("sample_jobs.json"):
            cur.execute(
                "INSERT INTO public.jobs (title, company, location, experience_level, salary_range, description, apply_url) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id",
                (j["title"], j["company"], j["location"], j["experience_level"], j["salary_range"], j["description"], j["apply_url"]),
            )
            jid = cur.fetchone()[0]
            for sn in j["required_skills"]:
                sid = skill_map.get(sn)
                if sid:
                    cur.execute("INSERT INTO public.job_skills (job_id, skill_id) VALUES (%s, %s) ON CONFLICT DO NOTHING", (jid, sid))

    cur.execute("SELECT COUNT(*) FROM public.quiz_questions")
    if cur.fetchone()[0] == 0:
        for q in _load("quiz_questions.json"):
            sid = skill_map.get(q["skill"])
            if sid:
                cur.execute(
                    "INSERT INTO public.quiz_questions (skill_id, question, options_json, correct_index, explanation, difficulty) VALUES (%s,%s,%s::jsonb,%s,%s,%s)",
                    (sid, q["question"], json.dumps(q["options"]), q["correct_index"], q["explanation"], q["difficulty"]),
                )

    cur.execute("SELECT COUNT(*) FROM public.coding_problems")
    if cur.fetchone()[0] == 0:
        for p in _load("coding_problems.json"):
            sid = skill_map.get(p["skill"])
            cur.execute(
                "INSERT INTO public.coding_problems (title, statement, constraints_text, difficulty, skill_id, starter_code_json, examples_json, function_name) VALUES (%s,%s,%s,%s,%s,%s::jsonb,%s::jsonb,%s) RETURNING id",
                (p["title"], p["statement"], p["constraints"], p["difficulty"], sid, json.dumps(p["starter_code"]), json.dumps(p["examples"]), p["function_name"]),
            )
            pid = cur.fetchone()[0]
            for inp, exp, hidden in p["test_cases"]:
                cur.execute(
                    "INSERT INTO public.test_cases (problem_id, input, expected_output, is_hidden) VALUES (%s,%s,%s,%s)",
                    (pid, json.dumps(inp), json.dumps(exp), bool(hidden)),
                )

    cur.execute("SELECT COUNT(*) FROM public.question_bank")
    if cur.fetchone()[0] == 0:
        for q in _load("question_bank.json"):
            sid = skill_map.get(q["skill"])
            cur.execute(
                "INSERT INTO public.question_bank (skill_id, type, difficulty, question, ideal_points_json) VALUES (%s,%s,%s,%s,%s::jsonb)",
                (sid, q["type"], q["difficulty"], q["question"], json.dumps(q["ideal_points"])),
            )

    conn.commit()
    cur.close()
    conn.close()
    print("Live Supabase seeding completed successfully!")


if __name__ == "__main__":
    run_supabase_seed()
