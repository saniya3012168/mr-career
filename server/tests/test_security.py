from app import create_app


def test_money_and_grading_cannot_be_faked():
    c = create_app().test_client()
    t = c.post("/api/auth/register", json={"email": __import__("uuid").uuid4().hex + "@t.in", "password": "Secret@123"}).get_json()["token"]
    h = {"Authorization": f"Bearer {t}"}
    assert c.post("/api/wallet/recharge", json={"amount": 50000}, headers=h).status_code == 429
    assert c.post("/api/wallet/recharge", json={"amount": "abc"}, headers=h).status_code == 400
    cid = next(x["id"] for x in c.get("/api/consultants").get_json()["consultants"] if x["status"] != "offline")
    a = c.post("/api/appointments/book", json={"consultant_id": cid, "booking_type": "instant"}, headers=h).get_json()["appointment_id"]
    url = f"/api/appointments/{a}/complete"
    assert c.post(url, json={"billed_minutes": 500}, headers=h).get_json()["billed_minutes"] == 1
    assert c.post(url, json={}, headers=h).status_code == 409
    tests = c.post("/api/coding/hidden-tests/1", headers=h).get_json()["tests"]
    assert all(x["expected_output"] is None for x in tests if x["is_hidden"])
    r = c.post("/api/coding/submit", json={"problem_id": 1, "passed": 99, "total": 99}, headers=h).get_json()
    assert r["all_passed"] is False
