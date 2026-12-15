# Development Guide

## Requirements

- Python 3.10 or newer
- uv
- Node.js 20 or newer
- npm
- PostgreSQL for database-backed development

## Initial setup

From the repository root:

```bash
cp .env.example .env
uv sync
cd frontend
npm install
npm run build
cd ..
```

Update `.env` before starting database-backed features.

## Running separate development servers

Terminal 1:

```bash
uv run uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2:

```bash
cd frontend
npm run dev
```

Vite serves the UI and forwards API requests to FastAPI.

## Running a combined local build

```bash
cd frontend
npm run build
cd ..
uv run uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

## Validation

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

Backend:

```bash
uv run python -c "from backend.main import app; print(app.title)"
uv run uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

There is currently no automated test suite. Add focused tests for behavior that would fail without the change.

## Database behavior

The SQLAlchemy engine is created from `DATABASE_URL`. PostgreSQL URLs using `postgres://` are normalized to `postgresql://`.

The database modules are foundational and are not yet mounted by the FastAPI application. Authentication routes and schema registration should be completed deliberately rather than enabled from an incomplete prototype.
