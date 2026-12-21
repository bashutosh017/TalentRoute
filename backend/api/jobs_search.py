import json
import os
import re
import threading
from typing import Any
from urllib.parse import quote, urlencode, urljoin
from urllib.request import urlopen
import urllib.error

from pathlib import Path
from backend.logging_config import attach_file_log



from fastapi import APIRouter, HTTPException, Query
from playwright.sync_api import BrowserContext, Error as PlaywrightError
from playwright.sync_api import Playwright, sync_playwright

router = APIRouter(
    prefix="/api/jobs/search",
    tags=["Jobs"],
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
logger = attach_file_log(
    logger_name="talentroute.jobs_search",
    log_file=PROJECT_ROOT / "logs" / "jobs_search.log",
) 

BASE_URL = "https://www.naukri.com"
CARD_SELECTOR = ".srp-jobtuple-wrapper, article.jobTuple"
MIN_JOBS = 4
MAX_PAGES = 3
PROFILE_DIR = "naukri-profile"
# Only one browser can use the profile folder at a time.
BROWSER_LOCK = threading.Lock()
RUST_JOB_SEARCH_URL = os.getenv("JOB_SEARCH_URL", "http://127.0.0.1:3001")


def search_rust_service(
    role: str,
    location: str,
    min_jobs: int,
) -> dict[str, Any]:
    """Call the Rust job-search service while preserving the FastAPI contract."""
    params = urlencode({
        "role": role,
        "location": location,
        "min_jobs": min_jobs,
    })
    url = f"{RUST_JOB_SEARCH_URL.rstrip('/')}/api/jobs/search?{params}"
    try:
        with urlopen(url, timeout=35) as response:
            data = json.load(response)
    except (OSError, json.JSONDecodeError, urllib.error.HTTPError) as exc:
        raise RuntimeError(f"Rust job-search service unavailable: {exc}") from exc

    if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
        raise RuntimeError("Rust job-search service returned an invalid response.")
    return data


def slugify(text: str) -> str:
    text = text.strip().lower()
    for old, new in (("c++", "c plus plus"), ("c#", "c sharp"), (".net", " dot net")):
        text = text.replace(old, new)
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def build_url(role: str, location: str, page_no: int) -> str:
    path = f"{slugify(role)}-jobs-in-{slugify(location)}"
    if page_no > 1:
        path += f"-{page_no}"
    return f"{BASE_URL}/{path}?k={quote(role.strip())}&l={quote(location.strip())}"


def parse_api(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse the JSON from Naukri's internal search API."""
    jobs = []
    for job in data.get("jobDetails") or []:
        info = {p.get("type"): p.get("label") for p in job.get("placeholders") or []}
        link = job.get("jdURL")
        skills = job.get("tagsAndSkills") or []
        if isinstance(skills, str):
            skills = [skill.strip() for skill in skills.split(",") if skill.strip()]
        jobs.append({
            "title": job.get("title"),
            "company": job.get("companyName"),
            "experience": info.get("experience"),
            "salary": info.get("salary"),
            "location": info.get("location"),
            "skills": skills,
            "link": urljoin(BASE_URL, link) if link else None,
        })
    return jobs


def parse_page(page: Any) -> list[dict[str, Any]]:
    """Fallback: read the job cards shown on screen."""
    return page.locator(CARD_SELECTOR).evaluate_all("""
        cards => cards.map(card => {
            const text = s => card.querySelector(s)?.innerText.trim() || null;
            return {
                title: text('a.title'),
                company: text('a.comp-name'),
                experience: text('.expwdth'),
                salary: text('.sal-wrap span[title], .sal'),
                location: text('.locWdth'),
                skills: [...card.querySelectorAll('ul.tags-gt li')]
                    .map(li => li.innerText.trim()),
                link: card.querySelector('a.title')?.href || null
            };
        }).filter(job => job.title)
    """)


def launch_browser(p: Playwright) -> BrowserContext:
    """Open the installed Chrome off-screen with a saved profile."""
    return p.chromium.launch_persistent_context(
        PROFILE_DIR,
        headless=True,
        viewport={"width": 1280, "height": 800},
    )


def scrape_page(context: BrowserContext, url: str) -> list[dict[str, Any]]:
    api_jobs = []

    def handle_response(response):
        if "/jobapi/v3/search" in response.url and response.status == 200:
            try:
                api_jobs.extend(parse_api(response.json()))
            except (TypeError, ValueError) as exc:
                print(f"Could not read job search response: {exc}")

    page = context.new_page()
    page.on("response", handle_response)
    try:
        response = page.goto(url, wait_until="domcontentloaded", timeout=60000)
        if response and response.status in (403, 429):
            raise RuntimeError(
                f"Naukri denied the automated search (HTTP {response.status})."
            )
        if response and response.status >= 400:
            raise RuntimeError(f"Naukri responded with HTTP {response.status}.")
        page.wait_for_selector(CARD_SELECTOR, timeout=45000)
        page.wait_for_timeout(2000)
        return api_jobs + parse_page(page)
    except PlaywrightError as exc:
        if api_jobs:
            return api_jobs
        raise RuntimeError(
            "Naukri did not return job listings; the live search timed out or was blocked."
        ) from exc
    finally:
        page.close()


def scrape_naukri(
    role: str,
    location: str,
    min_jobs: int = MIN_JOBS,
) -> list[dict[str, Any]]:
    if not slugify(role) or not slugify(location):
        raise ValueError("Job role and location cannot be empty.")

    jobs: dict[str | tuple[str, str], dict[str, Any]] = {}

    with BROWSER_LOCK, sync_playwright() as p:
        context = launch_browser(p)
        try:
            for page_no in range(1, MAX_PAGES + 1):
                url = build_url(role, location, page_no)
                try:
                    page_jobs = scrape_page(context, url)
                except RuntimeError:
                    if jobs:
                        break  # keep what earlier pages returned
                    raise
                for job in page_jobs:
                    key = (
                        job.get("link")
                        or (
                            (job.get("title") or "").strip().lower(),
                            (job.get("company") or "").strip().lower()
                        )
                    )
                    if key and key != ("", ""):
                        jobs[key] = job
                if len(jobs) >= min_jobs:
                    break
        finally:
            context.close()

    return list(jobs.values())


def search_adzuna(role: str, location: str, limit: int) -> list[dict[str, Any]]:
    """Search Adzuna's official API (India)."""
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")
    if not app_id or not app_key:
        raise RuntimeError("Set ADZUNA_APP_ID and ADZUNA_APP_KEY to use Adzuna.")

    params = urlencode({
        "app_id": app_id,
        "app_key": app_key,
        "what": role,
        "where": location,
        "results_per_page": limit,
    })
    url = f"https://api.adzuna.com/v1/api/jobs/in/search/1?{params}"
    try:
        with urlopen(url, timeout=30) as response:
            data = json.load(response)
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"Adzuna request failed: {exc}") from exc

    return [
        {
            "title": job.get("title"),
            "company": (job.get("company") or {}).get("display_name"),
            "experience": None,
            "salary": job.get("salary_min"),
            "location": (job.get("location") or {}).get("display_name"),
            "skills": [],
            "link": job.get("redirect_url"),
        }
        for job in data.get("results") or []
    ]


@router.get("")
def search_jobs(
    role: str = Query(..., min_length=1),
    location: str = Query(..., min_length=1),
    min_jobs: int = Query(default=MIN_JOBS, ge=1, le=20),
):
    try:
        rust_result = search_rust_service(role, location, min_jobs)
        return rust_result
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as rust_exc:
        try:
            jobs = scrape_naukri(role, location, min_jobs=min_jobs)
            return {"total": len(jobs), "jobs": jobs, "source": "live"}
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except (PlaywrightError, RuntimeError) as exc:
            try:
                jobs = search_adzuna(role, location, min_jobs)
                return {"total": len(jobs), "jobs": jobs, "source": "adzuna"}
            except RuntimeError as fallback_exc:
                raise HTTPException(
                    status_code=502,
                    detail=f"{rust_exc} {exc} {fallback_exc}",
                ) from fallback_exc


if __name__ == "__main__":
    role = input("Enter Job you want: ")
    location = input("Location: ")
    print(json.dumps(search_jobs(role, location, MIN_JOBS), indent=2))