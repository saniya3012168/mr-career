"""Coding Arena routes (F8) — never executes arbitrary user code on Flask server!

Supports safe client-side sandboxed execution (JavaScript Web Worker + Python fallback)
plus optional Judge0 server-side execution for Java/C++ when JUDGE0_KEY is configured.
"""
import json

from flask import Blueprint, g, jsonify, request

from config import Config
from db import _gen_id, _now_iso, execute, parse_json, query_all, query_one
from middleware.auth_guard import require_auth
from middleware.rate_limit import limiter
from services.badges_service import check_and_award_badges, touch_streak
from services.skill_verifier import apply_code_result

coding_bp = Blueprint("coding", __name__, url_prefix="/api/coding")


@coding_bp.get("/problems")
@require_auth
def list_problems():
    rows = query_all(
        """SELECT p.id, p.title, p.difficulty, p.skill_id, s.name as skill_name
           FROM coding_problems p LEFT JOIN skills s ON s.id = p.skill_id
           ORDER BY CASE p.difficulty WHEN 'easy' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END, p.id"""
    )
    solved_rows = query_all("SELECT DISTINCT problem_id FROM code_submissions WHERE user_id = ? AND status = 'passed'", (g.user_id,))
    solved = {r["problem_id"] for r in solved_rows}
    for r in rows:
        r["solved"] = r["id"] in solved
    return jsonify({"problems": rows, "judge0_enabled": Config.JUDGE0_ENABLED})


@coding_bp.get("/problems/<int:pid>")
@require_auth
def get_problem(pid):
    p = query_one(
        """SELECT p.*, s.name as skill_name
           FROM coding_problems p LEFT JOIN skills s ON s.id = p.skill_id
           WHERE p.id = ?""",
        (pid,),
    )
    if not p:
        return jsonify({"error": "Problem not found."}), 404
    # ONLY return public sample tests (`is_hidden = 0`). Never expose hidden test cases here!
    samples = query_all("SELECT id, input, expected_output FROM test_cases WHERE problem_id = ? AND is_hidden = 0", (pid,))
    for tc in samples:
        tc["input"] = parse_json(tc["input"], tc["input"])
        tc["expected_output"] = parse_json(tc["expected_output"], tc["expected_output"])
    total_tests = (query_one("SELECT COUNT(*) as c FROM test_cases WHERE problem_id = ?", (pid,)) or {}).get("c", 0)
    return jsonify({
        "problem": {
            "id": p["id"],
            "title": p["title"],
            "statement": p["statement"],
            "constraints": p["constraints_text"],
            "difficulty": p["difficulty"],
            "skill_id": p["skill_id"],
            "skill_name": p["skill_name"],
            "function_name": p["function_name"],
            "starter_code": parse_json(p["starter_code_json"], {}),
            "examples": parse_json(p["examples_json"], []),
            "sample_tests": samples,
            "total_tests_count": total_tests,
        },
        "judge0_enabled": Config.JUDGE0_ENABLED,
    })


@coding_bp.post("/hidden-tests/<int:pid>")
@require_auth
@limiter.limit("30 per hour")
def fetch_hidden_for_submit(pid):
    """Returns test cases strictly on explicit Submit click for browser-sandboxed JS/Python run."""
    tests = query_all("SELECT id, input, expected_output, is_hidden FROM test_cases WHERE problem_id = ?", (pid,))
    out = []
    for t in tests:
        out.append({
            "id": t["id"],
            "input": parse_json(t["input"], t["input"]),
            "expected_output": None if t["is_hidden"] else parse_json(t["expected_output"], t["expected_output"]),
            "is_hidden": bool(t["is_hidden"]),
        })
    return jsonify({"tests": out})


@coding_bp.post("/submit")
@require_auth
@limiter.limit("30 per hour")
def record_submission():
    data = request.get_json(silent=True) or {}
    pid = int(data.get("problem_id") or 0)
    language = (data.get("language") or "javascript").lower()
    code = (data.get("code") or "")[:20000]
    outputs = data.get("outputs")
    outputs = outputs if isinstance(outputs, dict) else {}
    runtime_ms = int(data.get("runtime_ms") or 0)

    p = query_one("SELECT id, skill_id FROM coding_problems WHERE id = ?", (pid,))
    if not p:
        return jsonify({"error": "Problem not found."}), 404
    # Graded here: expected answers for hidden tests never leave the server.
    tests = query_all("SELECT id, expected_output FROM test_cases WHERE problem_id = ?", (pid,))
    graded = {str(t["id"]): str(t["id"]) in outputs and outputs[str(t["id"])] == parse_json(t["expected_output"], t["expected_output"]) for t in tests}
    passed, db_total = sum(graded.values()), len(tests)
    all_passed = db_total > 0 and passed == db_total
    status = "passed" if all_passed else "failed"

    execute(
        """INSERT INTO code_submissions (id, user_id, problem_id, language, code, status, passed, total, runtime_ms, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (_gen_id(), g.user_id, pid, language, code, status, passed, db_total, runtime_ms, _now_iso()),
    )
    ver = apply_code_result(g.user_id, p["skill_id"], all_passed)
    streak = touch_streak(g.user_id)
    new_badges = check_and_award_badges(g.user_id)

    return jsonify({
        "status": status,
        "passed": passed,
        "total": db_total,
        "all_passed": all_passed,
        "graded": graded,
        "verified_level": ver.get("verified_level"),
        "score": ver.get("score"),
        "streak": streak,
        "new_badges": new_badges,
    })


@coding_bp.get("/submissions")
@require_auth
def my_submissions():
    rows = query_all(
        """SELECT cs.id, cs.problem_id, p.title, cs.language, cs.status, cs.passed, cs.total, cs.runtime_ms, cs.created_at
           FROM code_submissions cs JOIN coding_problems p ON p.id = cs.problem_id
           WHERE cs.user_id = ? ORDER BY cs.created_at DESC LIMIT 25""",
        (g.user_id,),
    )
    return jsonify({"submissions": rows})
