"""AI Career Coach service with profile context injection and daily cap."""
from datetime import date

from config import Config
from db import _gen_id, _now_iso, execute, query_all, query_one
from services.gap_analyzer import analyze_gap
from services.llm_client import call_llm
from services.skill_verifier import compute_and_record_score


def get_daily_count(user_id: str) -> int:
    today = date.today().isoformat()
    row = query_one(
        "SELECT COUNT(*) as c FROM coach_messages WHERE user_id = ? AND role = 'user' AND created_at LIKE ?",
        (user_id, f"{today}%"),
    )
    return int((row or {}).get("c", 0))


def chat_with_coach(user_id: str, message: str) -> dict:
    used = get_daily_count(user_id)
    if used >= Config.DAILY_COACH_LIMIT:
        return {
            "reply": f"You've reached your daily limit of {Config.DAILY_COACH_LIMIT} AI Career Coach messages. Come back tomorrow, or book an instant 1:1 session with a live career consultant!",
            "limit_reached": True,
            "remaining": 0,
        }

    profile = query_one("SELECT * FROM profiles WHERE user_id = ?", (user_id,)) or {}
    score_info = compute_and_record_score(user_id, record_history=False)
    occ = score_info.get("occupation") or {"id": 1, "title": "Software Engineer"}
    user_skills = query_all(
        "SELECT us.*, s.name, s.category FROM user_skills us JOIN skills s ON s.id = us.skill_id WHERE us.user_id = ?",
        (user_id,),
    )
    req_skills = query_all(
        "SELECT os.skill_id, os.weight, os.required_level, s.name, s.category FROM occupation_skills os JOIN skills s ON s.id = os.skill_id WHERE os.occupation_id = ?",
        (occ["id"],),
    )
    gap = analyze_gap(user_skills, req_skills)
    top_gaps = [m["name"] for m in gap["missing"][:5]]
    weak_list = [w["name"] for w in gap["weak"][:3]]

    system_prompt = (
        f"You are Mr.Career AI Coach — concise, encouraging, and deeply practical for Indian tech students and professionals. "
        f"User: {profile.get('name', 'Student')}. Target Role: {occ['title']}. "
        f"Verified Skill Score: {score_info['total']}/900. "
        f"Missing Skills: {', '.join(top_gaps) or 'None'}. Weak Skills: {', '.join(weak_list) or 'None'}. "
        f"Give crisp actionable advice in 3-5 bullet points. Mention our Quiz, Coding Arena, Interview Room, or booking a 1:1 consultant when helpful."
    )

    def _fallback():
        msg_l = message.lower()
        gap_str = ", ".join(top_gaps[:3]) if top_gaps else "advanced system design"
        if "resume" in msg_l:
            return (
                f"Here is a focused resume upgrade plan for **{occ['title']}** (current score: **{score_info['total']}/900**):\n\n"
                f"• **Lead with measurable impact:** Rewrite project bullets as *Action + Tech + Metric* (e.g., 'Cut API latency by 38% using Redis caching').\n"
                f"• **Surface missing keywords honestly:** Once you practice them, add projects covering **{gap_str}**.\n"
                f"• **Verify claims:** Passing a Skill Quiz and Coding challenge upgrades your score automatically with Verified badges.\n"
                f"• **Test alignment:** Paste a live job description into the **Resume vs JD Heatmap** page to spot red/amber gaps instantly."
            )
        if "interview" in msg_l or "hr" in msg_l or "prep" in msg_l:
            return (
                f"To sharpen your **{occ['title']}** interview readiness:\n\n"
                f"• **Unlock the 150-point Interview bucket:** Open the **Adaptive Interview Room** and try *Strict Tech Lead* mode (5 questions).\n"
                f"• **Use STAR for HR rounds:** Situation → Task → Action → measurable Result (keep answers 60–90 seconds).\n"
                f"• **Expect probing on your gaps:** Prepare crisp trade-offs and mini-examples for **{gap_str}**.\n"
                f"• **Live polish:** For human feedback, book a 15-min mock session with **Meera Kulkarni** or **Priya Nair** in **Consultants**."
            )
        if "salary" in msg_l or "ctc" in msg_l or "job" in msg_l:
            return (
                f"Positioning yourself for higher-paying **{occ['title']}** roles:\n\n"
                f"• **Push your score past 650/900:** Verified coding + interview scores noticeably improve shortlist readiness.\n"
                f"• **Target top-match jobs first:** Visit **Jobs** to filter Bengaluru / Pune / Hyderabad / Remote openings by match %.\n"
                f"• **Close high-weight gaps:** Prioritize **{gap_str}** over lower-impact tools.\n"
                f"• **Negotiation tip:** Always anchor with market bands and your verified project proof—not just current CTC."
            )
        return (
            f"Hi {profile.get('name', 'there').split()[0]}! Looking at your **{occ['title']}** profile (**{score_info['total']}/900**):\n\n"
            f"• **Top Priority Gaps:** Close **{gap_str}** next—each verified skill directly lifts your Skill Score.\n"
            f"• **Quick Win Today:** Take one 10-minute **Skill Quiz** (+verified level 1) and solve 1 **Coding Arena** problem (+verified level 2).\n"
            f"• **30-Day Roadmap:** Check the **Future Simulator** to preview how many more jobs unlock as you close each gap.\n"
            f"• **Need human clarity?** You can instant-chat or book a video slot with our online mentors on the **Consultants** page."
        )

    reply = call_llm(system_prompt, message, max_tokens=420, temperature=0.4, fallback_fn=_fallback)
    now = _now_iso()
    execute("INSERT INTO coach_messages (id, user_id, role, content, created_at) VALUES (?, ?, 'user', ?, ?)", (_gen_id(), user_id, message, now))
    execute("INSERT INTO coach_messages (id, user_id, role, content, created_at) VALUES (?, ?, 'assistant', ?, ?)", (_gen_id(), user_id, reply, now))
    return {"reply": reply, "limit_reached": False, "remaining": max(0, Config.DAILY_COACH_LIMIT - used - 1)}
