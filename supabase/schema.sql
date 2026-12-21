-- ===========================================================================
-- Developer Portfolio — Supabase PostgreSQL Schema
-- Safe to re-run (idempotent table, grant, policy, and bucket setup).
-- ===========================================================================

create extension if not exists pgcrypto;

-- 1. Education
create table if not exists public.education (
  id text primary key,
  degree text not null,
  institution text not null,
  period text not null default '',
  meta text not null default '',
  sort_order integer not null default 0,
  created_at timestamptz not null default now()
);

-- 2. Credentials (Certifications & Activities)
create table if not exists public.credentials (
  id text primary key,
  type text not null default 'Certification',
  title text not null,
  issuer text not null default '',
  year text not null default '',
  url text not null default '',
  sort_order integer not null default 0,
  created_at timestamptz not null default now()
);

-- 3. Contact Messages (private — written/read via backend service role only)
create table if not exists public.contact_messages (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null,
  subject text not null,
  message text not null,
  created_at timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- Row Level Security (RLS) & Data API Grants
-- ---------------------------------------------------------------------------
alter table public.education enable row level security;
alter table public.credentials enable row level security;
alter table public.contact_messages enable row level security;

-- Explicit read grants for public display tables (Data API compatibility)
grant select on public.education to anon, authenticated;
grant select on public.credentials to anon, authenticated;

-- Public read policies (using TO clause per Supabase best practices)
drop policy if exists "Public read education" on public.education;
create policy "Public read education"
  on public.education for select
  to anon, authenticated
  using (true);

drop policy if exists "Public read credentials" on public.credentials;
create policy "Public read credentials"
  on public.credentials for select
  to anon, authenticated
  using (true);

-- Ensure contact_messages stays locked down to service_role only
revoke all on public.contact_messages from anon, authenticated;

-- ---------------------------------------------------------------------------
-- Supabase Storage bucket (public resume PDF bucket, max 5 MB, PDF only)
-- Expected object path: resume/latest-resume.pdf
-- ---------------------------------------------------------------------------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('portfolio-assets', 'portfolio-assets', true, 5242880, array['application/pdf'])
on conflict (id) do update set
  public = excluded.public,
  file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;
