-- ==========================================================
-- 005_agency_consultants.sql — Consulting Agency, Consultants,
-- Availability Slots, Instant + Scheduled Appointments, Wallets,
-- Live Session Messages, Reviews, Notifications
-- ==========================================================

create table if not exists public.consultants (
  id uuid primary key default gen_random_uuid(),
  user_id uuid unique references auth.users(id) on delete set null,
  name text not null,
  email text unique not null,
  title text not null,
  avatar_url text default '',
  bio text default '',
  specializations_json jsonb not null default '[]'::jsonb,
  languages_json jsonb not null default '["English", "Hindi"]'::jsonb,
  modes_json jsonb not null default '["chat", "audio", "video"]'::jsonb,
  experience_years numeric(4,1) not null default 5,
  rate_per_min integer not null default 25,
  slot_price_15m integer not null default 299,
  slot_price_30m integer not null default 499,
  slot_price_60m integer not null default 899,
  commission_pct numeric(5,2) not null default 20.0,
  status text not null default 'online' check (status in ('online', 'busy', 'offline')),
  rating_avg numeric(3,2) not null default 4.8,
  reviews_count integer not null default 0,
  total_sessions integer not null default 0,
  is_verified boolean not null default true,
  is_active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.consultant_availability (
  id serial primary key,
  consultant_id uuid not null references public.consultants(id) on delete cascade,
  day_of_week integer not null check (day_of_week between 0 and 6),
  start_time text not null,
  end_time text not null,
  is_available boolean not null default true
);

create table if not exists public.wallets (
  user_id uuid primary key references auth.users(id) on delete cascade,
  balance integer not null default 0,
  currency text not null default 'INR',
  updated_at timestamptz not null default now()
);

create table if not exists public.wallet_transactions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  type text not null check (type in ('credit', 'debit', 'refund')),
  amount integer not null,
  description text not null,
  reference_id text default '',
  payment_gateway text default 'wallet_sim',
  created_at timestamptz not null default now()
);

create table if not exists public.appointments (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references auth.users(id) on delete cascade,
  consultant_id uuid not null references public.consultants(id) on delete cascade,
  booking_type text not null check (booking_type in ('instant', 'scheduled')),
  mode text not null check (mode in ('chat', 'audio', 'video')),
  scheduled_at timestamptz,
  duration_min integer not null default 30,
  rate_per_min integer not null default 0,
  amount integer not null default 0,
  agency_fee integer not null default 0,
  status text not null default 'confirmed' check (status in ('pending', 'confirmed', 'live', 'completed', 'cancelled')),
  topic text default '',
  career_brief_json jsonb not null default '{}'::jsonb,
  consultant_notes text default '',
  room_code text default '',
  billed_minutes integer not null default 0,
  started_at timestamptz,
  ended_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.consultation_messages (
  id uuid primary key default gen_random_uuid(),
  appointment_id uuid not null references public.appointments(id) on delete cascade,
  sender_id uuid not null references auth.users(id) on delete cascade,
  sender_role text not null,
  message text not null,
  created_at timestamptz not null default now()
);

create table if not exists public.consultant_reviews (
  id uuid primary key default gen_random_uuid(),
  appointment_id uuid unique not null references public.appointments(id) on delete cascade,
  student_id uuid not null references auth.users(id) on delete cascade,
  consultant_id uuid not null references public.consultants(id) on delete cascade,
  rating integer not null check (rating between 1 and 5),
  comment text default '',
  created_at timestamptz not null default now()
);

create table if not exists public.notifications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  title text not null,
  body text default '',
  type text default 'info',
  is_read boolean not null default false,
  created_at timestamptz not null default now()
);

alter table public.consultants enable row level security;
alter table public.consultant_availability enable row level security;
alter table public.wallets enable row level security;
alter table public.wallet_transactions enable row level security;
alter table public.appointments enable row level security;
alter table public.consultation_messages enable row level security;
alter table public.consultant_reviews enable row level security;
alter table public.notifications enable row level security;

create policy "consultants_public_read" on public.consultants
  for select using (is_active = true or public.current_user_role() = 'admin' or user_id = auth.uid());
create policy "consultants_admin_all" on public.consultants
  for all using (public.current_user_role() = 'admin') with check (public.current_user_role() = 'admin');
create policy "consultants_self_update" on public.consultants
  for update using (user_id = auth.uid());

create policy "availability_public_read" on public.consultant_availability for select using (true);
create policy "availability_manage" on public.consultant_availability
  for all using (
    public.current_user_role() = 'admin'
    or exists (select 1 from public.consultants c where c.id = consultant_id and c.user_id = auth.uid())
  );

create policy "wallets_owner_or_admin" on public.wallets
  for select using (user_id = auth.uid() or public.current_user_role() = 'admin');
create policy "wallet_tx_owner_or_admin" on public.wallet_transactions
  for select using (user_id = auth.uid() or public.current_user_role() = 'admin');

create policy "appointments_participants_or_admin" on public.appointments
  for select using (
    student_id = auth.uid()
    or public.current_user_role() = 'admin'
    or exists (select 1 from public.consultants c where c.id = consultant_id and c.user_id = auth.uid())
  );

create policy "consultation_messages_participants" on public.consultation_messages
  for all using (
    exists (
      select 1 from public.appointments a
      left join public.consultants c on c.id = a.consultant_id
      where a.id = appointment_id and (a.student_id = auth.uid() or c.user_id = auth.uid())
    )
  );

create policy "reviews_public_read" on public.consultant_reviews for select using (true);
create policy "reviews_student_insert" on public.consultant_reviews for insert with check (student_id = auth.uid());

create policy "notifications_owner_all" on public.notifications
  for all using (user_id = auth.uid()) with check (user_id = auth.uid());
