# TalentRoute

TalentRoute is an early-career internship discovery platform for students and people starting their careers. It combines a React/Vite interface with a FastAPI backend and includes career-matching datasets and a PyTorch training workflow.

## Features

- Responsive landing page for first-time job seekers
- Hash-based navigation for Home, About, Log in, and Sign up views
- Early-career role, skills, and opportunity messaging
- Career prediction using the trained PyTorch model and its saved encoders
- Live Naukri job searches by career and location, returned directly to the user
- FastAPI authentication, career, and job-search endpoints
- SQLAlchemy database foundation and Pydantic user schemas
- Career and industry dataset preparation utilities
- PyTorch career/industry matching model and saved encoders
- Render deployment configuration for a single Python web service

## Technology

### Frontend

- React 19
- Vite 8
- JavaScript
- ESLint

### Backend

- Python 3.10+
- FastAPI
- Uvicorn
- SQLAlchemy
- PostgreSQL/psycopg
- Pydantic

### Data and matching

- Polars
- Pandas
- NumPy
- PyTorch
- scikit-learn
- Joblib

## Project structure

```text
TalentRoute/
├── backend/
│   ├── main.py          # FastAPI application and static frontend serving
│   ├── api/             # API modules
│   ├── core/            # Application settings
│   ├── db/              # SQLAlchemy engine and database setup
│   ├── models/          # Database models
│   └── schemas/         # Request and response schemas
├── frontend/
│   ├── src/             # React application
│   ├── public/          # Static assets
│   └── dist/            # Production build output
├── datasets/            # Training and cleaning data/scripts
├── model/               # Model training code and saved artifacts
├── app.py               # Minimal FastAPI entry module
├── pyproject.toml       # Python dependencies
├── render.yaml          # Render deployment configuration
└── uv.lock              # Locked Python dependencies
```

## Prerequisites

- Python 3.10 or newer
- Node.js 20 or newer
- npm
- uv
- PostgreSQL, when using database-backed features

Install uv if it is not already available:

```bash
pip install uv
```

## Local setup

Clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd TalentRoute
```

Create a local environment file:

```bash
cp .env.example .env
```

Update `DATABASE_URL` as needed. The default format is:

```dotenv
APP_NAME=TalentRoute
APP_VERSION=V1.0
DATABASE_URL=postgresql://postgres:password@localhost:5432/TalentRoute
SECRET_KEY=replace-with-a-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

The backend normalizes `postgres://` URLs to `postgresql://`. Percent-encode special characters in database passwords.

## Running locally

### Development: frontend and backend separately

Install Python dependencies:

```bash
uv sync
uv run playwright install chromium
```

Install frontend dependencies:

```bash
cd frontend
npm install
```

Start FastAPI:

```bash
uv run uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

In another terminal, start Vite:

```bash
cd frontend
npm run dev
```

Open the URL printed by Vite (usually `http://localhost:5173`). Vite proxies `/api` requests to FastAPI.

### Production-style build

Build the React application:

```bash
cd frontend
npm run build
cd ..
```

Start the combined app:

```bash
uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`.

## API

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Reports backend availability |
| `POST` | `/api/demo` | Accepts a JSON message and returns it as an echo |
| `POST` | `/api/career/predict` | Predicts career and industry from recognized skills |
| `GET` | `/api/jobs/search` | Searches Naukri by role and location and returns results directly; does not use `jobs.json` |
| `POST` | `/api/auth/register` | Registers a user account |
| `POST` | `/api/auth/login` | Returns an access token |
| `GET` | `/docs` | Opens the FastAPI Swagger UI |
| `GET` | `/redoc` | Opens the ReDoc API documentation |

Career prediction uses the feature encoders in `model/internmatch_encoders.joblib` and the weights in `model/internmatch_model.pth`. It currently consumes technical skills, soft skills, and tools/certifications; the submitted graduation course and branch are not model inputs.

Live job search requires a location and the Playwright Chromium browser, which the Render build installs.

Example health request:

```bash
curl http://localhost:8000/api/health
```

Example demo request:

```bash
curl -X POST http://localhost:8000/api/demo \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello from TalentRoute"}'
```

## Frontend commands

Run these from `frontend/`:

```bash
npm run dev
npm run build
npm run lint
npm run preview
```

## Data and model workflow

Training data and prepared datasets are stored in `datasets/`. The main training script in `model/model1.py`:

1. Reads `datasets/Cleaned_data.csv`
2. Encodes skills, career paths, and industry domains
3. Trains a multi-output PyTorch neural network
4. Saves `TalentRoute_model.pth` and `TalentRoute_encoders.joblib`

The repository also contains pre-trained artifacts in `model/`:

- `internmatch_model.pth`
- `internmatch_encoders.joblib`

Run or modify the training script from the repository root:

```bash
python model/model1.py
```

Training dependencies are not all declared in `pyproject.toml`, so install additional data/model packages in the development environment as needed.

## Deploying with Render

The included `render.yaml` defines a Python web service named `TalentRoute`.

The Render build command builds the frontend and synchronizes Python dependencies:

```bash
cd frontend && npm install && npm run build && cd .. && uv sync
```

The start command runs:

```bash
uv run uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

Set `DATABASE_URL` and any authentication secrets in the Render service environment before enabling database-backed features.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `APP_NAME` | `TalentRoute` | Application name |
| `APP_VERSION` | `V1.0` | Application version |
| `DATABASE_URL` | Local PostgreSQL URL | SQLAlchemy database connection |
| `SECRET_KEY` | Not set | Signing secret for authentication tokens |
| `ALGORITHM` | `HS256` | Token signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Access-token lifetime |

## Current development status

- Implemented: responsive interface, hash navigation, account registration/login, career prediction, live job search, and static production serving
- Career model: `model/internmatch_model.pth` with encoders from `model/internmatch_encoders.joblib`
- Job search: `backend/api/jobs_search.py` searches by role and location and returns live results directly without reading or writing `jobs.json`

## Documentation

- [Development guide](docs/DEVELOPMENT.md)
- [API guide](docs/API.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [Changelog](CHANGELOG.md)

## License

No license has been specified for this repository. All rights are reserved unless and until a license is approved. Do not reuse or distribute the project commercially or otherwise without the maintainers' permission.
