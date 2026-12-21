-- ===========================================================================
-- Developer Portfolio — Seed Data for Aryan Giri
-- Run AFTER supabase/schema.sql in your Supabase project's SQL Editor.
-- Safe to re-run (upserts by primary key id).
-- Kept in sync with frontend/src/data/portfolio.js and backend/app/data/fallback.py.
-- ===========================================================================

-- 1. Education (3 rows)
insert into public.education (id, degree, institution, period, meta, sort_order)
values
  (
    'edu-1',
    'B.Tech in Computer Science & Engineering (AI & ML)',
    'Bansal Institute of Science and Technology, Bhopal',
    '2025 — 2029',
    'CGPA: 8.3 · Second-year undergraduate focused on Artificial Intelligence, Machine Learning, programming, and problem-solving.',
    1
  ),
  (
    'edu-2',
    'Class XII (Higher Secondary)',
    'Senior Secondary Education',
    'Completed',
    'Score: 85.4%',
    2
  ),
  (
    'edu-3',
    'Class X (Secondary)',
    'Secondary Education',
    'Completed',
    'Score: 87.4%',
    3
  )
on conflict (id) do update set
  degree = excluded.degree,
  institution = excluded.institution,
  period = excluded.period,
  meta = excluded.meta,
  sort_order = excluded.sort_order;

-- 2. Credentials — Certifications & Activities (6 rows)
insert into public.credentials (id, type, title, issuer, year, url, sort_order)
values
  (
    'cert-cs50p',
    'Certification',
    'CS50P — Introduction to Programming with Python',
    'Harvard University',
    '2026',
    '',
    1
  ),
  (
    'cert-ar',
    'Certification',
    'Augmented Reality Workshop',
    'Arexa & Bharat XR',
    '2025',
    '',
    2
  ),
  (
    'cert-interview',
    'Certification',
    'Interviewing Skills',
    'Saylor Academy',
    '2025',
    '',
    3
  ),
  (
    'act-sih',
    'Activity',
    'Smart India Hackathon Participation',
    'Smart India Hackathon',
    '2026',
    '',
    4
  ),
  (
    'act-bgi',
    'Activity',
    'BGI Hackathon Participation',
    'BGI Hackathon',
    '2025',
    '',
    5
  ),
  (
    'act-english-club',
    'Activity',
    'Joint Secretary, English Club',
    'Bansal Institute of Science and Technology, Bhopal',
    'Current',
    '',
    6
  )
on conflict (id) do update set
  type = excluded.type,
  title = excluded.title,
  issuer = excluded.issuer,
  year = excluded.year,
  url = excluded.url,
  sort_order = excluded.sort_order;
