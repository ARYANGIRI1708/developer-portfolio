# Aryan Giri — Developer Portfolio

A lightweight, maintainable full-stack portfolio built with balanced neutral colors, editorial typography (`Newsreader`, `Inter`, `IBM Plex Mono`), subtle scroll choreography, and ready-to-connect integration hooks for Supabase, Resend, Docker, and Render.

## Stack

- **Frontend:** React.js, Vite, JavaScript, HTML5, CSS3 (custom-property design system)
- **Backend:** Python, FastAPI, Uvicorn, Pydantic v2, HTTPX
- **Database, Auth & Storage:** Supabase (PostgreSQL, Auth JWT, Storage)
- **Email:** Resend (transactional contact notifications)
- **Deployment:** Docker (multi-stage build), Render (`render.yaml`)
- **Version Control:** Git, GitHub

## Project Structure

```text
developer-portfolio/
├── .dockerignore              # Keeps node_modules, .venv, .env out of Docker context
├── .env.example               # Unified environment variable template
├── .gitignore                 # Excludes secrets, build artifacts, venv, node_modules
├── Dockerfile                 # Multi-stage Vite build -> FastAPI runtime
├── render.yaml                # Render Blueprint
├── README.md
├── supabase/
│   ├── schema.sql             # PostgreSQL tables + idempotent RLS policies
│   └── seed.sql               # Seed rows matching Aryan Giri's education & credentials
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js         # Proxies /api -> localhost:8000 in dev
│   ├── public/
│   │   └── favicon.svg        # AG monogram favicon
│   └── src/
│       ├── main.jsx           # React entry point + stylesheet load order
│       ├── App.jsx            # Root layout, hash routing (#admin), API hydration
│       ├── styles/
│       │   ├── tokens.css     # Color palette, themes, typography, spacing, motion
│       │   ├── base.css       # Reset, utilities, reveal animation, reduced motion
│       │   ├── components.css # Buttons, pills, cards, forms
│       │   └── sections.css   # Section-level responsive layouts
│       ├── data/portfolio.js  # Frontend fallback content (Aryan Giri)
│       ├── hooks/             # useTheme, useScrollSpy, useRevealObserver
│       ├── lib/api.js         # Fetch client for FastAPI endpoints (+ 422 formatting)
│       └── components/        # Navbar, SectionRail, Hero, About, Education, Skills,
│                              # Credentials, Contact, AdminPanel, Footer, Icons
└── backend/
    ├── .env.example           # Backend-only environment variable template
    ├── requirements.txt       # Python dependencies
    └── app/
        ├── main.py            # FastAPI app, CORS, SPA static serving
        ├── config.py          # Pydantic BaseSettings (reads .env and ../.env)
        ├── schemas.py         # Request / response contracts
        ├── data/fallback.py   # Backend fallback content (Aryan Giri)
        ├── services/          # Supabase HTTPX client + Resend email helper
        └── routers/           # health, portfolio, contact, admin
```

## Updating Portfolio Content

- Personal details, education, skills, certifications, and activities live in sync in:
  - `frontend/src/data/portfolio.js` (immediate client fallback)
  - `backend/app/data/fallback.py` (FastAPI fallback when Supabase is unconfigured)
  - `supabase/seed.sql` (PostgreSQL seed data for live Supabase hydration)

## Local Development

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # (or cp .env.example .env)
uvicorn app.main:app --reload --port 8000
```

API docs are available at `http://localhost:8000/api/docs`.

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Requests to `/api/*` are proxied automatically to `http://localhost:8000`.

## Supabase & Resend Setup (Next Phase)

1. Create a Supabase project and run `supabase/schema.sql` in the SQL Editor.
2. Run `supabase/seed.sql` in the SQL Editor to populate `education` and `credentials`.
3. In **Storage**, create a public bucket named `portfolio-assets` (expected resume path: `resume/latest-resume.pdf`).
4. In **Authentication → Users**, create your owner account email and password (add that email to `ADMIN_ALLOWED_EMAILS`).
5. Create a [Resend](https://resend.com) API key and verify your sender domain (or use `onboarding@resend.dev` for testing).
6. Copy `.env.example` to `.env` (or `backend/.env`) and fill in the values (or configure them in Render).
7. Visit `/#admin` to sign in, inspect contact inquiries, and upload your resume PDF to Supabase Storage.

## Docker & Render Deployment

### Local Docker Check

```bash
docker build -t developer-portfolio .
docker run -p 8000:8000 --env-file .env developer-portfolio
```

### Render

1. Push this repository to GitHub.
2. In Render, choose **New → Blueprint** and select the repository (`render.yaml` is detected automatically).
3. Provide the secret environment variables marked `sync: false`.
4. Render builds the multi-stage Docker image and serves both the compiled React app and FastAPI API from one Web Service, probed at `/api/health`.
