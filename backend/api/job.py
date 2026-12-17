import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(
    prefix="/api/jobs",
    tags=["Jobs"]
)

# Repository root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Existing scraper output
JOBS_FILE = PROJECT_ROOT / "jobs.json"


@router.get("")
def get_jobs(
    role: str | None = None,
    location: str | None = None,
    limit: int = Query(default=50, ge=1, le=200)
):
    if not JOBS_FILE.exists():
        return {
            "total": 0,
            "jobs": []
        }

    try:
        with JOBS_FILE.open("r", encoding="utf-8") as file:
            jobs = json.load(file)

    except (json.JSONDecodeError, OSError):
        raise HTTPException(
            status_code=500,
            detail="Could not read job listings."
        )

    if not isinstance(jobs, list):
        raise HTTPException(
            status_code=500,
            detail="Invalid jobs data format."
        )

    # Filter by job title
    if role:
        role = role.strip().lower()
        jobs = [
            job for job in jobs
            if role in (job.get("title") or "").lower()
        ]

    # Filter by location
    if location:
        location = location.strip().lower()
        jobs = [
            job for job in jobs
            if location in (job.get("location") or "").lower()
        ]

    return {
        "total": len(jobs),
        "jobs": jobs[:limit]
    }


@router.get("/recommendations")
def get_job_recommendations(
    q: str = Query(..., min_length=1),
    limit: int = Query(default=50, ge=1, le=200),
):
    if not JOBS_FILE.exists():
        return {"total": 0, "jobs": [], "recommendations": []}

    try:
        with JOBS_FILE.open("r", encoding="utf-8") as file:
            jobs = json.load(file)
    except (json.JSONDecodeError, OSError):
        raise HTTPException(status_code=500, detail="Could not read job listings.")

    if not isinstance(jobs, list):
        raise HTTPException(status_code=500, detail="Invalid jobs data format.")

    query = q.strip().lower()
    terms = [term for term in query.replace("/", " ").split() if len(term) > 1]
    matching = [
        job for job in jobs
        if any(
            term in (
                f"{job.get('title') or ''} "
                f"{job.get('company') or ''} "
                f"{job.get('location') or ''}"
            ).lower()
            for term in terms
        )
    ]

    matching = matching[:limit]
    return {"total": len(matching), "jobs": matching, "recommendations": matching}
