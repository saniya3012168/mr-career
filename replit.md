# Mr.Career 2.0 + Consulting Agency — Project Memory (Prompt 0)

## Project Overview
Mr.Career 2.0 is a closed-loop AI Career Intelligence & Consulting Agency platform combining:
- Resume parsing, skill extraction, 900-point verified Skill Score, career role matching, skill gap analysis, job matching, and learning resources (F1–F2)
- AI Career Coach with voice-enabled animated avatar (F3)
- Adaptive Interview Room with pressure modes & Interview-to-Score loop (F4–F6)
- Skill Verification Quizzes with anti-cheat & badges (F7)
- Coding Arena with browser-side execution & optional Judge0 (F8)
- Admin Placement/Batch Analytics with CSV export (F9)
- Tier 3 Advanced Modules: Resume vs JD Heatmap (F10), Career Future Simulator (F11), Skill Decay & Market Pulse (F12), Daily Challenge/Streaks/Badges/Leaderboard (F13), Panel Interview (F14), Day-in-the-Life Simulation (F15)
- **Agency & Consulting Platform**: 3-role Auth (Student / Consultant / Admin), Astrotalk-style instant per-minute & scheduled slot consultant booking, INR Wallet & transactions, Live Chat/Audio/Video consultation room, Consultant Employee Portal, and Admin Agency Owner Dashboard.

## Stack
- **Frontend**: `client/` — React 18 + Vite + Vanilla CSS design system + React Router + Recharts + Lucide Icons + Monaco Editor + `@supabase/supabase-js`
- **Backend**: `server/` — Python Flask + REST + Flask-Limiter + scikit-learn + pypdf + python-docx + PyJWT + bcrypt
- **Database & Auth**: Dual-mode architecture:
  - Live **Supabase** (PostgreSQL + Auth + Storage + RLS) when valid `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_KEY`, and `DATABASE_URL` are configured.
  - Zero-config local **SQLite** fallback (`server/mrcareer.db`) for instant local testing before keys are attached.
- **LLM Gateway**: All AI calls pass through `server/services/llm_client.py` (OpenAI / Gemini / Smart Deterministic Fallback) with strict token caps and daily per-user limits.

## Privacy & Security Rules
1. `SUPABASE_SERVICE_KEY` and `JUDGE0_KEY` exist ONLY in `server/` environment variables — never in `client/`.
2. **Strict Privacy (RLS + Backend Guard)**: Admin sees aggregate scores, verified skills, progress, and agency booking/revenue metrics only. Student raw resumes and interview transcripts remain private to the student.
3. Hidden coding test cases (`is_hidden = true`) are never sent to clients before grading.
4. No arbitrary user code is ever executed on the Flask server.
5. Rate limits protect AI Coach (10/day), Interviews (3/day), and Code Runs (30/hour).

## Coding Conventions
- Frontend code strictly inside `client/`; backend code strictly inside `server/`.
- Modular small files, functional React components, Vanilla CSS tokens in `client/src/index.css`.
- Always preserve strict error handling, loading states, and empty states.
