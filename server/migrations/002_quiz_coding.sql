-- ==========================================================
-- 002_quiz_coding.sql — Score History, Quizzes, Coding Arena,
-- Badges, Daily Challenges, Streaks, Skill Trends
-- ==========================================================

create table if not exists public.score_history (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  total numeric(6,2) not null,
  breakdown_json jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists public.quiz_questions (
  id serial primary key,
  skill_id integer not null references public.skills(id) on delete cascade,
  question text not null,
  options_json jsonb not null,
  correct_index integer not null,
  explanation text default '',
  difficulty text default 'medium'
);

create table if not exists public.quiz_attempts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  skill_id integer not null references public.skills(id) on delete cascade,
  score_pct numeric(5,2) not null default 0,
  passed boolean not null default false,
  duration_sec integer not null default 0,
  answers_json jsonb default '[]'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists public.coding_problems (
  id serial primary key,
  title text not null,
  statement text not null,
  constraints_text text default '',
  difficulty text not null check (difficulty in ('easy', 'medium', 'hard')),
  skill_id integer references public.skills(id) on delete set null,
  starter_code_json jsonb not null default '{}'::jsonb,
  examples_json jsonb not null default '[]'::jsonb,
  function_name text default 'solve',
  time_limit_ms integer not null default 5000
);

create table if not exists public.test_cases (
  id serial primary key,
  problem_id integer not null references public.coding_problems(id) on delete cascade,
  input text not null,
  expected_output text not null,
  is_hidden boolean not null default false
);

create table if not exists public.code_submissions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  problem_id integer not null references public.coding_problems(id) on delete cascade,
  language text not null,
  code text not null,
  status text not null,
  passed integer not null default 0,
  total integer not null default 0,
  runtime_ms integer not null default 0,
  created_at timestamptz not null default now()
);

create table if not exists public.badges (
  id serial primary key,
  code text unique not null,
  name text not null,
  description text default '',
  icon text default 'award',
  rule text default ''
);

create table if not exists public.user_badges (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  badge_id integer not null references public.badges(id) on delete cascade,
  earned_at timestamptz not null default now(),
  unique (user_id, badge_id)
);

create table if not exists public.daily_challenges (
  id serial primary key,
  challenge_date date unique not null,
  quiz_question_id integer references public.quiz_questions(id),
  problem_id integer references public.coding_problems(id)
);

create table if not exists public.streaks (
  user_id uuid primary key references auth.users(id) on delete cascade,
  current_streak integer not null default 0,
  best_streak integer not null default 0,
  last_date date
);

create table if not exists public.skill_trends (
  skill_id integer not null references public.skills(id) on delete cascade,
  month text not null,
  job_count integer not null default 0,
  primary key (skill_id, month)
);

-- Enable RLS
alter table public.score_history enable row level security;
alter table public.quiz_questions enable row level security;
alter table public.quiz_attempts enable row level security;
alter table public.coding_problems enable row level security;
alter table public.test_cases enable row level security;
alter table public.code_submissions enable row level security;
alter table public.badges enable row level security;
alter table public.user_badges enable row level security;
alter table public.daily_challenges enable row level security;
alter table public.streaks enable row level security;
alter table public.skill_trends enable row level security;

-- Owner / Admin read-only aggregate policies
create policy "score_history_owner_or_admin" on public.score_history
  for select using (user_id = auth.uid() or public.current_user_role() = 'admin');
create policy "score_history_owner_insert" on public.score_history
  for insert with check (user_id = auth.uid());

create policy "quiz_attempts_owner_all" on public.quiz_attempts
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "quiz_attempts_admin_select" on public.quiz_attempts
  for select using (public.current_user_role() = 'admin');

-- Code submissions remain private to owner (Admin only sees verified counts)
create policy "code_submissions_owner_all" on public.code_submissions
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());

-- Hidden test cases MUST NEVER be readable by clients! Only service_role bypasses RLS.
create policy "test_cases_public_sample_only" on public.test_cases
  for select using (is_hidden = false and auth.role() = 'authenticated');

create policy "quiz_questions_auth_read" on public.quiz_questions for select using (auth.role() = 'authenticated');
create policy "coding_problems_auth_read" on public.coding_problems for select using (auth.role() = 'authenticated');
create policy "badges_auth_read" on public.badges for select using (auth.role() = 'authenticated');
create policy "user_badges_owner_or_admin" on public.user_badges
  for select using (user_id = auth.uid() or public.current_user_role() = 'admin');
create policy "user_badges_owner_insert" on public.user_badges for insert with check (user_id = auth.uid());
create policy "daily_challenges_auth_read" on public.daily_challenges for select using (auth.role() = 'authenticated');
create policy "streaks_owner_all" on public.streaks for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "skill_trends_auth_read" on public.skill_trends for select using (auth.role() = 'authenticated' or auth.role() = 'anon');
