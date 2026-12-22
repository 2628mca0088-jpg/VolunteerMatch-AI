# VolunteerMatch AI

An AI-powered volunteer–NGO matching and coordination platform. Volunteers build a profile (skills, interests, availability, location, preferences) and get explainable, personalized opportunity matches; NGOs publish opportunities, review AI-ranked applicants, and coordinate tasks/events; admins moderate users and NGO verification.

## Features

- **Authentication & RBAC:** register, login, JWT access/refresh, role-protected routes and API endpoints (`volunteer`, `ngo`, `admin`).
- **Explainable matching engine:** deterministic weighted scoring (skills 35%, interests 25%, availability 20%, experience 10%, location/work mode 10%) producing a 0–100 score, component breakdown, matched/missing skills, and plain-language explanation/improvement tips. Weights are configurable. AI providers only rephrase/generate text — they never invent scores.
- **Volunteer:** profile editor, opportunity discovery with search/filters/sort by match, full match breakdown, apply/save, application tracking + withdrawal, assigned tasks, event calendar, participation history, notifications, **VolunteerMate AI** assistant.
- **NGO:** dashboard with real analytics, opportunity CRUD + publish/draft, applicant review ranked by match score, accept/reject with notifications, task assignment, event scheduling with volunteer conflict detection.
- **Admin:** platform overview, user activation/deactivation, NGO verification, opportunity moderation.
- **Analytics:** real database-driven charts (applications by month, volunteer hours, opportunities by cause, cause distribution).
- **Zero-key AI fallback:** works completely without paid API keys; optional OpenAI/Gemini integration via environment variables.

## Tech stack

| Layer | Stack |
| --- | --- |
| Frontend | React 19, Vite, TypeScript, Tailwind CSS v4, React Router, Axios, Recharts, Lucide |
| Backend | Python 3.12, FastAPI, SQLAlchemy, Pydantic v2, python-jose (JWT), passlib, Uvicorn |
| Database | SQLite (local zero-config default) / PostgreSQL (Docker & production via `DATABASE_URL`) |
| Tests | Pytest + FastAPI TestClient |

## Project structure

```text
VolunteerMatch/
├── backend/
│   ├── app/
│   │   ├── api/               # auth, volunteers, opportunities, matching, ngos, tasks, events, notifications, analytics, ai, admin
│   │   ├── core/              # config, security, dependencies
│   │   ├── database/          # session, demo seed
│   │   ├── models/            # SQLAlchemy models & enums
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # matching/engine.py, ai/service.py, notifications, analytics
│   │   └── main.py            # FastAPI app
│   ├── tests/test_api.py
│   └── requirements.txt
├── frontend/src/
│   ├── api/  components/  context/  layouts/  pages/ (auth, volunteer, ngo, admin, shared)
│   └── App.tsx
├── docker/                    # Dockerfile.backend, Dockerfile.frontend, nginx.conf
├── docker-compose.yml         # Postgres + backend + frontend
└── .env.example
```

## Run locally

### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/api/health`

Tables are created and demo data is seeded automatically on first startup (`SEED_DEMO_DATA=true`).

### Frontend
```powershell
cd frontend
npm install
npm run dev
```
- App: `http://localhost:5173` (Vite proxies `/api` to `http://localhost:8000`)

### Docker (full stack with PostgreSQL)
```powershell
copy .env.example .env   # optional; edit SECRET_KEY for production
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`

## Demo credentials

| Role | Email | Password |
| --- | --- | --- |
| Volunteer | `volunteer@demo.com` | `Demo@123` |
| NGO | `ngo@demo.com` | `Demo@123` |
| Admin | `admin@demo.com` | `Demo@123` |

## Tests

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```
```powershell
cd frontend
npm run build
```

## Configuration

Copy `.env.example` to `.env` to override defaults:

- `DATABASE_URL` — SQLite URL by default; PostgreSQL in Docker/prod.
- `SECRET_KEY` — JWT signing key; **must be changed in production**.
- `CORS_ORIGINS` — comma-separated allowed origins.
- `AI_PROVIDER` — `fallback` (default, no keys needed), `openai`, or `gemini`.
- `OPENAI_API_KEY` / `GEMINI_API_KEY` — optional keys for assistant/explanation text.
- `SEED_DEMO_DATA` — seed demo accounts and data on first startup.

## Production notes

Set a strong `SECRET_KEY`, use PostgreSQL, set `SEED_DEMO_DATA=false`, restrict `CORS_ORIGINS`, and serve behind HTTPS. Matching scores remain deterministic and explainable regardless of AI provider configuration.

## Project Maintainers

Developed and maintained as a collaborative MCA team project.

### Repository
GitHub: https://github.com/2628mca0088-jpg/VolunteerMatch-AI
