-- ==========================================================
-- 001_init.sql — Mr.Career 2.0 Core Schema + RLS + Storage
-- Paste into Supabase Dashboard → SQL Editor → Run
-- ==========================================================

create extension if not exists "pgcrypto";

-- 1. Profiles (extends auth.users)
create table if not exists public.profiles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid unique not null references auth.users(id) on delete cascade,
  name text not null default '',
  email text not null default '',
  phone text default '',
  role text not null default 'student' check (role in ('student', 'consultant', 'admin')),
  education text default 'UG' check (education in ('Diploma', 'UG', 'PG')),
  experience_years numeric(4,1) not null default 0,
  certifications_count integer not null default 0,
  interests text default '',
  target_occupation_id integer,
  city text default '',
  bio text default '',
  opt_in_leaderboard boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Helper to check role from profiles without recursion
create or replace function public.current_user_role()
returns text language sql stable security definer set search_path = public as $$
  select role from public.profiles where user_id = auth.uid() limit 1;
$$;

-- 2. Resumes (PRIVATE TO OWNER ONLY — never exposed to Admin or Consultants)
create table if not exists public.resumes (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  file_name text default '',
  file_path text default '',
  raw_text text not null default '',
  uploaded_at timestamptz not null default now()
);

-- 3. Skills master catalog
create table if not exists public.skills (
  id serial primary key,
  name text unique not null,
  category text not null default 'General'
);

-- 4. User skills (with verified_level 0..3 and last_used for Skill Decay)
create table if not exists public.user_skills (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  skill_id integer not null references public.skills(id) on delete cascade,
  level integer not null default 2 check (level between 1 and 5),
  source text not null default 'auto',
  verified_level integer not null default 0 check (verified_level between 0 and 3),
  last_used date default current_date,
  unique (user_id, skill_id)
);

-- 5. Occupations & required skills
create table if not exists public.occupations (
  id serial primary key,
  title text unique not null,
  description text default '',
  avg_salary_lpa text default '',
  category text default 'Engineering'
);

create table if not exists public.occupation_skills (
  occupation_id integer not null references public.occupations(id) on delete cascade,
  skill_id integer not null references public.skills(id) on delete cascade,
  weight numeric(4,2) not null default 1.0,
  required_level integer not null default 3 check (required_level between 1 and 5),
  primary key (occupation_id, skill_id)
);

-- 6. Jobs & required skills
create table if not exists public.jobs (
  id serial primary key,
  title text not null,
  company text not null,
  location text not null,
  experience_level text default 'Fresher / 0-2 yrs',
  salary_range text default '',
  description text default '',
  apply_url text default '#',
  posted_at timestamptz default now()
);

create table if not exists public.job_skills (
  job_id integer not null references public.jobs(id) on delete cascade,
  skill_id integer not null references public.skills(id) on delete cascade,
  primary key (job_id, skill_id)
);

-- 7. Learning resources
create table if not exists public.learning_resources (
  id serial primary key,
  skill_id integer not null references public.skills(id) on delete cascade,
  title text not null,
  provider text not null,
  url text not null,
  duration text default '',
  level text default 'Beginner'
);

-- 8. Recommendations & Coach messages
create table if not exists public.recommendations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  type text not null,
  payload jsonb not null default '{}'::jsonb,
  score numeric(6,2) default 0,
  created_at timestamptz not null default now()
);

create table if not exists public.coach_messages (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('user', 'assistant')),
  content text not null,
  created_at timestamptz not null default now()
);

-- Enable Row Level Security on every table
alter table public.profiles enable row level security;
alter table public.resumes enable row level security;
alter table public.skills enable row level security;
alter table public.user_skills enable row level security;
alter table public.occupations enable row level security;
alter table public.occupation_skills enable row level security;
alter table public.jobs enable row level security;
alter table public.job_skills enable row level security;
alter table public.learning_resources enable row level security;
alter table public.recommendations enable row level security;
alter table public.coach_messages enable row level security;

-- Profiles RLS: user manages self; admin can read summary profile rows
create policy "profiles_select_self_or_admin" on public.profiles
  for select using (user_id = auth.uid() or public.current_user_role() = 'admin');
create policy "profiles_insert_self" on public.profiles
  for insert with check (user_id = auth.uid());
create policy "profiles_update_self" on public.profiles
  for update using (user_id = auth.uid());

-- Resumes RLS: STRICTLY OWNER ONLY (Admin & Consultants CANNOT read)
create policy "resumes_owner_all" on public.resumes
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());

-- User skills RLS: owner full access; admin read-only aggregate analytics
create policy "user_skills_owner_all" on public.user_skills
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "user_skills_admin_select" on public.user_skills
  for select using (public.current_user_role() = 'admin');

-- Recommendations & coach messages: owner only
create policy "recommendations_owner_all" on public.recommendations
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy "coach_messages_owner_all" on public.coach_messages
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());

-- Reference catalogs: authenticated read-only, nobody writes from client
create policy "skills_read_auth" on public.skills for select using (auth.role() = 'authenticated' or auth.role() = 'anon');
create policy "occupations_read_auth" on public.occupations for select using (auth.role() = 'authenticated' or auth.role() = 'anon');
create policy "occupation_skills_read_auth" on public.occupation_skills for select using (auth.role() = 'authenticated' or auth.role() = 'anon');
create policy "jobs_read_auth" on public.jobs for select using (auth.role() = 'authenticated' or auth.role() = 'anon');
create policy "job_skills_read_auth" on public.job_skills for select using (auth.role() = 'authenticated' or auth.role() = 'anon');
create policy "learning_resources_read_auth" on public.learning_resources for select using (auth.role() = 'authenticated' or auth.role() = 'anon');

-- Private Storage bucket for resumes (owner folder only)
insert into storage.buckets (id, name, public)
values ('resumes', 'resumes', false)
on conflict (id) do nothing;

create policy "resumes_bucket_owner_select" on storage.objects
  for select using (bucket_id = 'resumes' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "resumes_bucket_owner_insert" on storage.objects
  for insert with check (bucket_id = 'resumes' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "resumes_bucket_owner_delete" on storage.objects
  for delete using (bucket_id = 'resumes' and (storage.foldername(name))[1] = auth.uid()::text);
