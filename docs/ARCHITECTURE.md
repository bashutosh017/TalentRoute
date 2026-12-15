# Architecture

## Overview

TalentRoute uses a React frontend and a FastAPI backend. In production, FastAPI serves the compiled Vite application and exposes API routes under `/api`.

```text
Browser
  |
  | HTML, CSS, JavaScript
  v
FastAPI static frontend
  |
  | /api/*
  v
FastAPI routes
  |
  v
SQLAlchemy
  |
  v
PostgreSQL
```

## Frontend

The frontend lives in `frontend/`.

- Vite handles development and production builds.
- React renders the public pages.
- Hash routes handle client-side navigation.
- Development mode displays the API demonstration component.
- Production builds are emitted to `frontend/dist/`.

## Backend

The active application is `backend/main.py`. It:

- Initializes FastAPI.
- Defines health and demo endpoints.
- Mounts `/assets` from the frontend build.
- Returns `frontend/dist/index.html` for unmatched frontend routes.
- Returns JSON 404 responses for unknown API paths.

`app.py` contains a minimal standalone FastAPI entry module and is not the primary Render application.

## Configuration

`backend/core/config.py` loads environment variables and a small set of `.env` locations. It provides application metadata and database/auth settings.

Database configuration is isolated in `backend/db/connection.py`:

- SQLAlchemy engine
- Session factory
- `get_db` dependency

SQLite-style connections use `check_same_thread=False`; PostgreSQL connections use SQLAlchemy connection pooling.

## Data model foundation

`backend/models/user.py` defines a SQLAlchemy user entity. `backend/schemas/user.py` and `backend/schemas/auth.py` define Pydantic response and authentication shapes.

These modules are foundational and should be treated as incomplete until route registration, password hashing, table initialization, migrations, and authentication middleware are implemented.

## Data and matching

The `datasets/` directory contains source, cleaned, and generated career/job datasets. `model/model1.py` trains a multi-output PyTorch network for career and industry prediction.

The model stores:

- Model weights
- Input feature dimensions
- Career and industry class counts
- Skill multi-label encoders
- Career and industry label encoders

## Deployment

`render.yaml` uses one Python web service. Render builds the frontend, synchronizes Python dependencies, and starts Uvicorn on the platform-provided port.
