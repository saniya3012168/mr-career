-- ==========================================================
-- 003_interview.sql — Question Bank, Adaptive & Panel Interviews
-- STRICT PRIVACY: Transcripts (interview_turns.answer_text) are
-- readable ONLY by the student owner, never by Admin or Consultants.
-- ==========================================================

create table if not exists public.question_bank (
  id serial primary key,
  skill_id integer references public.skills(id) on delete set null,
  type text not null check (type in ('hr', 'tech', 'behavioral', 'mixed')),
  difficulty text not null check (difficulty in ('easy', 'medium', 'hard')),
  question text not null,
  ideal_points_json jsonb not null default '[]'::jsonb
);

create table if not exists public.interview_sessions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  occupation_id integer references public.occupations(id) on delete set null,
  mode text not null default 'mixed',
  pressure text not null default 'friendly_hr',
  is_panel boolean not null default false,
  status text not null default 'active',
  total_questions integer not null default 5,
  total_score numeric(5,2) default 0,
  started_at timestamptz not null default now(),
  ended_at timestamptz
);

create table if not exists public.interview_turns (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null references public.interview_sessions(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  turn_order integer not null default 1,
  interviewer_role text default 'AI Interviewer',
  question text not null,
  answer_text text not null default '',
  skill_id integer references public.skills(id) on delete set null,
  relevance numeric(4,2) default 0,
  depth numeric(4,2) default 0,
  clarity numeric(4,2) default 0,
  structure numeric(4,2) default 0,
  tip text default '',
  filler_count integer not null default 0,
  created_at timestamptz not null default now()
);

alter table public.question_bank enable row level security;
alter table public.interview_sessions enable row level security;
alter table public.interview_turns enable row level security;

create policy "question_bank_read_auth" on public.question_bank
  for select using (auth.role() = 'authenticated');

-- Admin can inspect aggregate session scores/counts (NOT transcripts!)
create policy "interview_sessions_owner_all" on public.interview_sessions
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "interview_sessions_admin_select" on public.interview_sessions
  for select using (public.current_user_role() = 'admin');

-- STRICT PRIVACY: Interview answer transcripts are OWNER ONLY
create policy "interview_turns_owner_all" on public.interview_turns
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());
