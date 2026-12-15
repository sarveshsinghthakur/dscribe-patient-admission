# Careflow — Patient Admission Management

A full-stack patient admission dashboard built for the DScribe Full Stack Developer Intern Round 1 assignment. The interface is React; the API uses FastAPI (Python, not Node.js), SQLAlchemy and persistent SQLite/PostgreSQL storage.

> Demo records are synthetic. Do not enter real patient information in the public demo.

## Features

- Add, view, edit and delete records (with a confirmation before deletion); mark patients discharged.
- Search by patient name and filter by Ward, Department and Doctor.
- Responsive dashboard: sortable-width desktop table and mobile patient cards.
- Matching frontend/backend validation for required fields, letter-only names, whole-number age (0–120), approved select values, and non-future admission dates.
- Clear field-level validation errors from the API; selection choices are served and enforced by the backend.
- No login or signup.
- Local SQLite persistence across server restarts; PostgreSQL connection for hosted deployment.

## Stack

- Frontend: React 18, Vite, lucide-react (npm).
- Backend: Python 3.12, FastAPI, Pydantic, SQLAlchemy.
- Database: SQLite locally; PostgreSQL (Neon) for the hosted deployment.
- Tests: pytest, FastAPI TestClient, SQLite.

## Live app

- Live app: https://careflow-orpin.vercel.app
- Public repository: https://github.com/sarveshsinghthakur/dscribe-patient-admission

## Run locally

Requires Python 3.12 and Node.js 22+ (with npm). From the repository root:

```bash
python -m venv .venv
# Windows: py -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Vite forwards `/api` to FastAPI on port 8000. The local SQLite file is created at `data/patients.db` and survives an API process restart.

## Test and production build

From the repository root:

```bash
pytest -q
cd frontend && npm run build
```

## Deploy with Vercel + Neon Postgres

The live demo is a single Vercel project from this repository:

- `vercel.json` installs/builds the Vite frontend (`cd frontend && npm ci`, `npm run build`) and serves `frontend/dist` as static output.
- `api/index.py` exports the FastAPI app as a Python serverless function. The rewrite `/api/(.*)` -> `/api/index.py` sends all API calls to it on the same origin, so the frontend needs no separate API URL.
- The persistent database is Neon PostgreSQL. The pooled `DATABASE_URL` is set only as a Vercel project environment variable (production and preview) and is never committed to this repository.
- Deployment Protection is set to preview deployments only, so the production URL above is publicly reachable.
- Health endpoint: `/api/health`.

The included `Dockerfile` and `render.yaml` are retained as alternative ways to run the same app (one Docker web service serving the built frontend from FastAPI, with `DATABASE_URL` supplied by the host):

```bash
docker build -t careflow .
docker run --rm -p 8000:8000 -e DATABASE_URL='postgresql+psycopg://USER:PASSWORD@HOST/DB?sslmode=require' careflow
```

## Screenshots

Desktop dashboard:

![Careflow desktop dashboard](docs/screenshot.png)

Mobile layout:

![Careflow mobile dashboard](docs/screenshot-mobile.png)

## Assignment submission links

- Public repository: https://github.com/sarveshsinghthakur/dscribe-patient-admission
- Live app: https://careflow-orpin.vercel.app

## Notes

The assignment brief does not prescribe allowed select values, so the app uses clear demo lists returned by `/api/config` and validated by the API. Seeded example patients are fictional. The hosted Neon PostgreSQL database persists records across restarts and redeploys. Never commit credentials or `.env` files.
