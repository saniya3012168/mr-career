"""Pytest suite covering Scorer v2, Skill Extractor, Interview Evaluator, Privacy & API flows."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.extractor import extract_skills
from services.interview_evaluator import count_fillers, evaluate_answer
from services.scorer import score_profile
from app import create_app


def test_scorer_v2_locked_interview():
    profile = {"experience_years": 2.5, "education": "UG", "certifications_count": 3}
    req = [{"skill_id": 1}, {"skill_id": 2}, {"skill_id": 3}, {"skill_id": 4}]
    user_skills = [
        {"skill_id": 1, "verified_level": 3},
        {"skill_id": 2, "verified_level": 0},
    ]
    res = score_profile(profile, user_skills, req, [])
    assert res["interview_locked"] is True
    assert res["breakdown"]["interview"]["score"] == 0
    assert res["breakdown"]["skill_match"]["score"] == 150.0  # 2/4 * 300
    assert res["breakdown"]["experience"]["score"] == 50.0    # 2.5/5 * 100
    assert res["breakdown"]["education"]["score"] == 45.0     # UG
    assert res["breakdown"]["certifications"]["score"] == 24.0  # 3/5 * 40
    assert res["total"] <= 900


def test_scorer_v2_unlocked_interview():
    profile = {"experience_years": 5, "education": "PG", "certifications_count": 5}
    req = [{"skill_id": 1}]
    user_skills = [{"skill_id": 1, "verified_level": 3}]
    res = score_profile(profile, user_skills, req, [{"total_score": 80}])
    assert res["interview_locked"] is False
    assert res["breakdown"]["interview"]["score"] == 120.0
    assert res["total"] == 870


def test_extractor_exact_and_alias():
    master = [
        {"id": 1, "name": "Python", "category": "Languages"},
        {"id": 2, "name": "PostgreSQL", "category": "Databases"},
        {"id": 3, "name": "Docker", "category": "Cloud"},
    ]
    found = extract_skills("Built backend APIs in Python with Postgres and container deployments.", master)
    names = {f["skill_name"] for f in found}
    assert "Python" in names
    assert "PostgreSQL" in names


def test_filler_word_counter_and_evaluator():
    txt = "Um, basically in my project I, like, used Python and SQL to improve latency by 30%."
    assert count_fillers(txt) >= 3
    ev = evaluate_answer("Explain Python project", txt, "Python", "friendly_hr")
    for k in ("relevance", "depth", "clarity", "structure", "tip"):
        assert k in ev


def test_api_health_and_auth_privacy():
    app = create_app()
    client = app.test_client()

    # 1. Health check
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.get_json()["status"] == "ok"

    # 2. Public consultants catalog
    c = client.get("/api/consultants")
    assert c.status_code == 200
    assert len(c.get_json()["consultants"]) >= 6

    # 3. Student login
    sl = client.post("/api/auth/login", json={"email": "aarav@student.in", "password": "Student@123", "role": "student"})
    assert sl.status_code == 200
    s_token = sl.get_json()["token"]
    s_hdr = {"Authorization": f"Bearer {s_token}"}

    # Student cannot access Admin console
    assert client.get("/api/admin/overview", headers=s_hdr).status_code == 403

    # 4. Admin login & privacy check (no raw resume or interview transcripts!)
    al = client.post("/api/auth/login", json={"email": "admin@mrcareer.in", "password": "Admin@123", "role": "admin"})
    assert al.status_code == 200
    a_hdr = {"Authorization": f"Bearer {al.get_json()['token']}"}
    st = client.get("/api/admin/students", headers=a_hdr)
    assert st.status_code == 200
    students = st.get_json()["students"]
    assert len(students) >= 1
    for row in students:
        assert "raw_text" not in row
        assert "answer_text" not in row

    # 5. Consultant login
    cl = client.post("/api/auth/login", json={"email": "priya@mrcareer.in", "password": "Consult@123", "role": "consultant"})
    assert cl.status_code == 200
    c_hdr = {"Authorization": f"Bearer {cl.get_json()['token']}"}
    cd = client.get("/api/consultant/dashboard", headers=c_hdr)
    assert cd.status_code == 200
    assert cd.get_json()["consultant"]["name"] == "Priya Nair"
