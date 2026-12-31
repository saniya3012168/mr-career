-- ==========================================================
-- 004_teacher.sql — Placement Batches & Opt-in Score Sharing
-- Merged into Admin Agency Portal for cohort analytics & CSV export
-- ==========================================================

create table if not exists public.batches (
  id uuid primary key default gen_random_uuid(),
  admin_id uuid not null references auth.users(id) on delete cascade,
  name text not null,
  department text default 'Computer Science',
  join_code text unique not null,
  created_at timestamptz not null default now()
);

create table if not exists public.batch_members (
  batch_id uuid not null references public.batches(id) on delete cascade,
  student_id uuid not null references auth.users(id) on delete cascade,
  share_scores boolean not null default true,
  joined_at timestamptz not null default now(),
  primary key (batch_id, student_id)
);

alter table public.batches enable row level security;
alter table public.batch_members enable row level security;

create policy "batches_admin_manage" on public.batches
  for all using (public.current_user_role() = 'admin') with check (public.current_user_role() = 'admin');
create policy "batches_student_read" on public.batches
  for select using (auth.role() = 'authenticated');

create policy "batch_members_student_manage" on public.batch_members
  for all using (student_id = auth.uid()) with check (student_id = auth.uid());
create policy "batch_members_admin_select" on public.batch_members
  for select using (public.current_user_role() = 'admin' and share_scores = true);
