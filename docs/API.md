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

## Validation

The demo text is required and must contain between 1 and 500 characters. Invalid requests return a FastAPI validation response.

## Unknown routes

Unknown `/api/*` routes return `404 Not Found`. Other unmatched paths serve the React `index.html` for hash-based frontend navigation.
