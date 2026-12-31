"""Badge auto-awarding & Daily Streak tracker."""
from datetime import date, timedelta

from db import _gen_id, _now_iso, execute, query_one


def award_badge(user_id: str, badge_code: str):
    badge = query_one("SELECT id, name, icon FROM badges WHERE code = ?", (badge_code,))
    if not badge:
        return None
    exists = query_one("SELECT id FROM user_badges WHERE user_id = ? AND badge_id = ?", (user_id, badge["id"]))
    if exists:
        return None
    execute(
        "INSERT INTO user_badges (id, user_id, badge_id, earned_at) VALUES (?, ?, ?, ?)",
        (_gen_id(), user_id, badge["id"], _now_iso()),
    )
    execute(
        "INSERT INTO notifications (id, user_id, title, body, type, is_read, created_at) VALUES (?, ?, ?, ?, 'badge', 0, ?)",
        (_gen_id(), user_id, f"Badge Unlocked: {badge['name']}", "Congratulations on hitting a new milestone!", _now_iso()),
    )
    return badge


def check_and_award_badges(user_id: str) -> list[dict]:
    newly = []
    checks = [
        ("first_resume", (query_one("SELECT COUNT(*) as c FROM resumes WHERE user_id = ?", (user_id,)) or {}).get("c", 0) >= 1),
        ("first_quiz", (query_one("SELECT COUNT(*) as c FROM quiz_attempts WHERE user_id = ? AND passed = 1", (user_id,)) or {}).get("c", 0) >= 1),
        ("five_quizzes", (query_one("SELECT COUNT(*) as c FROM quiz_attempts WHERE user_id = ? AND passed = 1", (user_id,)) or {}).get("c", 0) >= 5),
        ("first_code", (query_one("SELECT COUNT(*) as c FROM code_submissions WHERE user_id = ? AND status = 'passed'", (user_id,)) or {}).get("c", 0) >= 1),
        ("first_interview", (query_one("SELECT COUNT(*) as c FROM interview_sessions WHERE user_id = ? AND status = 'completed'", (user_id,)) or {}).get("c", 0) >= 1),
        ("first_consult", (query_one("SELECT COUNT(*) as c FROM appointments WHERE student_id = ? AND status = 'completed'", (user_id,)) or {}).get("c", 0) >= 1),
        ("streak_7", (query_one("SELECT best_streak FROM streaks WHERE user_id = ?", (user_id,)) or {}).get("best_streak", 0) >= 7),
        ("score_600", ((query_one("SELECT total FROM score_history WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", (user_id,)) or {}).get("total", 0) >= 600)),
    ]
    for code, cond in checks:
        if cond:
            b = award_badge(user_id, code)
            if b:
                newly.append(b)
    return newly


def touch_streak(user_id: str) -> dict:
    today = date.today()
    today_s = today.isoformat()
    yesterday_s = (today - timedelta(days=1)).isoformat()
    row = query_one("SELECT * FROM streaks WHERE user_id = ?", (user_id,))
    if not row:
        execute("INSERT INTO streaks (user_id, current_streak, best_streak, last_date) VALUES (?, 1, 1, ?)", (user_id, today_s))
        return {"current_streak": 1, "best_streak": 1, "last_date": today_s}
    if row["last_date"] == today_s:
        return row
    cur = (row["current_streak"] + 1) if row["last_date"] == yesterday_s else 1
    best = max(row["best_streak"], cur)
    execute("UPDATE streaks SET current_streak = ?, best_streak = ?, last_date = ? WHERE user_id = ?", (cur, best, today_s, user_id))
    if best >= 7:
        award_badge(user_id, "streak_7")
    return {"current_streak": cur, "best_streak": best, "last_date": today_s}
