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

- Frontend: React 18, Vite, lucide-react.
- Backend: Python 3.12, FastAPI, Pydantic, SQLAlchemy.
- Database: SQLite locally; PostgreSQL in the Render blueprint.
- Tests: pytest, FastAPI TestClient, SQLite.

## Run locally

Requires Python 3.11+ and Node.js 22+ with Corepack/pnpm. From the repository root:

```bash
python -m venv .venv
# Windows: py -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

In another terminal:

```bash
cd frontend
corepack pnpm install
corepack pnpm dev
```

Open <http://localhost:5173>. Vite forwards `/api` to FastAPI on port 8000. The local SQLite file is created at `data/patients.db` and survives an API process restart.

## Test and production build

From the repository root:

```bash
pytest -q
cd frontend && corepack pnpm build
```

## Deploy with Render

The included `render.yaml` describes one Docker web service and a PostgreSQL database. Connect the repository in Render and create the Blueprint; Render supplies the database URL and port. The health endpoint is `/api/health`. The Docker image builds the React app and serves it from FastAPI on the same origin.

To run the container yourself:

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
- Live app: pending deployment.

## Notes

The assignment brief does not prescribe allowed select values, so the app uses clear demo lists returned by `/api/config` and validated by the API. Seeded example patients are fictional. Render free Postgres keeps records across restarts but expires 30 days after creation; upgrade before then to retain the hosted database. Never commit credentials or `.env` files.
