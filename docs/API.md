# API Guide

The FastAPI application is defined in `backend/main.py`.

Interactive documentation is available while the server is running:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

## Health

### `GET /api/health`

Returns backend availability.

Response:

```json
{
  "status": "ok",
  "message": "FastAPI is running."
}
```

Example:

```bash
curl http://localhost:8000/api/health
```

## Demo

### `POST /api/demo`

Accepts a message and echoes it back. The request is not stored.

Request:

```json
{
  "text": "Hello from TalentRoute"
}
```

Response:

```json
{
  "accepted": true,
  "message": "Demo request received. No data was stored.",
  "echo": "Hello from TalentRoute"
}
```

Example:

```bash
curl -X POST http://localhost:8000/api/demo \
  -H "Content-Type: application/json" \
  -d '{"text":"Hello from TalentRoute"}'
```

## Career prediction

### `POST /api/career/predict`

Predicts career and industry using `model/internmatch_model.pth` and the matching
skill encoders in `model/internmatch_encoders.joblib`.

Request:

```json
{
  "graduation_course": "BTech",
  "branch": "Computer Science and Engineering",
  "technical_skills": ["Python", "SQL"],
  "soft_skills": ["Problem Solving"],
  "tools_certifications": ["Git"]
}
```

The model uses technical skills, soft skills, and tools/certifications.
Graduation course and branch are accepted for the profile form but are not
features in the saved model. At least one submitted skill must match the
encoder vocabulary.

The response contains `career`, `predicted_career`, `alternatives`,
`industry_domain`, `confidence`, `unrecognized_skills`, and `explanation`.

## Live job search

### `GET /api/jobs/search?role=Python%20Developer&location=Bhubaneswar`

Searches Naukri using the requested role and location. The endpoint returns
`total`, `jobs`, and `source`. Results are returned directly in the response
and are not read from or written to `jobs.json`. The Rust job-search service
handles the live Naukri and Adzuna providers. FastAPI falls back to the existing
Python Naukri/Adzuna implementation if the Rust service is unavailable.
Chromium must be installed for the Python fallback.

## Validation

The demo text is required and must contain between 1 and 500 characters. Invalid requests return a FastAPI validation response.

## Unknown routes

Unknown `/api/*` routes return `404 Not Found`. Other unmatched paths serve the React `index.html` for hash-based frontend navigation.
