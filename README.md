# Mr.Career 2.0 + Consulting Agency

Closed-loop AI Career Intelligence platform paired with a live **Astrotalk-style Career Consultant Marketplace**, **Consultant Employee Portal**, and **Admin Agency Owner Console**.

## Demo Accounts (Ready Out of the Box)
| Portal | Email | Password |
|---|---|---|
| **Student / User** | `aarav@student.in` | `Student@123` |
| **Consultant / Employee** | `priya@mrcareer.in` | `Consult@123` |
| **Admin / Agency Owner** | `admin@mrcareer.in` | `Admin@123` |

*(Placement Batch join code for demo: `MRC2027`)*

## Features Included
- **Tier 1:** 3-role Auth, Profile, PDF/DOCX Resume upload & editable parser, Skill extraction, 900-pt Verified Skill Score + history chart, TF-IDF Career Roles, Skill Gap, 50 India-focused Jobs, Curated Learning Path, Voice AI Career Coach.
- **Tier 2:** Adaptive Interview Room (Friendly HR / Strict Tech Lead / Stress modes + voice/text + rubric radar + Interview-to-Score loop), Skill Verification Quizzes (10-min timer, shuffled MCQs, tab-switch anti-cheat, badges), Coding Arena (Monaco Editor, JS Web Worker + Pyodide Python sandbox, hidden test protection), Placement Batches + CSV export.
- **Tier 3:** Resume vs JD Heatmap (F10), Career Future Simulator (F11), Skill Decay & Market Pulse (F12), Daily Challenge / Streaks / Badges / Opt-in Leaderboard (F13), 3-Interviewer Panel Mode (F14), Day-in-the-Life Role Simulations (F15).
- **Agency & Consulting Platform:** Live consultant directory (online/busy/offline dots, filters, ratings, verified badges), BOTH instant per-minute wallet billing AND scheduled 15/30/60-min video/audio/chat slots, INR wallet recharge packs + transaction ledger, live chat/call room with auto-attached privacy-safe Career Brief, Consultant Employee Portal, and Admin Agency Owner Console.

## Privacy Rule (Strict)
Student **raw resumes** and **interview transcripts** are strictly private to the student owner (both in backend APIs and in Supabase RLS SQL migrations `001`–`005`). Admin sees aggregate scores, verified skills, progress metrics, bookings, and revenue only.

## Local Run Commands
```bash
# 0. Install
pip install -r server/requirements.txt
npm --prefix client install
# Production: FLASK_ENV=production JWT_SECRET=... gunicorn --chdir server app:app

# 1. Seed local database (idempotent)
python3 server/scripts/init_and_seed.py

# 2. Build frontend & run unified server on http://localhost:8000
cd client && npm run build && cd ..
python3 server/app.py

# Or run frontend dev server separately with hot reload on :3000
npm run dev:client
```

## Run Automated Tests
```bash
pytest server/tests -v
```

## Connecting Live Supabase & Optional API Keys Later
Copy `server/.env.example` to `server/.env` and fill:
1. `SUPABASE_URL` — Project URL
2. `SUPABASE_ANON_KEY` — Publishable key (`sb_publishable_...`)
3. `SUPABASE_SERVICE_KEY` — Secret / service role key (`sb_secret_...` — **server only!**)
4. `DATABASE_URL` — Session Pooler URI (`postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres`)

Run SQL files `server/migrations/001_init.sql` through `005_agency_consultants.sql` in **Supabase Dashboard → SQL Editor**, then run `python3 server/scripts/seed_db.py`.

Optional keys for upgrades: `OPENAI_API_KEY` or `GEMINI_API_KEY` (AI Coach & Interview LLM), `JUDGE0_URL` + `JUDGE0_KEY` (Java/C++ coding sandbox), `RAZORPAY_KEY_ID` + `RAZORPAY_KEY_SECRET` (live INR wallet checkout).
