FROM node:22-bookworm-slim AS frontend
WORKDIR /app
COPY frontend/package*.json ./frontend/
WORKDIR /app/frontend
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM rust:1.85-bookworm AS rust
WORKDIR /app/job-search
COPY job-search/Cargo.toml job-search/Cargo.lock* ./
COPY job-search/src ./src
RUN cargo build --release

FROM golang:1.22-bookworm AS golang
WORKDIR /app/redirect-service
COPY redirect-service/ ./
RUN CGO_ENABLED=0 go build -o redirect-service .

FROM python:3.11-slim-bookworm
WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock ./
RUN pip install --no-cache-dir uv \
    && uv sync --frozen

COPY backend ./backend
COPY app.py ./
COPY model ./model
COPY --from=frontend /app/frontend/dist ./frontend/dist
COPY --from=rust /app/job-search/target/release/talentroute-job-search /app/talentroute-job-search

COPY --from=golang /app/redirect-service/redirect-service /app/redirect-service

RUN uv run playwright install --with-deps chromium

ENV JOB_SEARCH_PORT=3001 \
    JOB_SEARCH_URL=http://127.0.0.1:3001

CMD ["/bin/sh", "-c", "/app/talentroute-job-search & JOB_SEARCH_PID=$!; /app/redirect-service & REDIRECT_PID=$!; trap 'kill $JOB_SEARCH_PID $REDIRECT_PID' TERM INT; uv run uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
