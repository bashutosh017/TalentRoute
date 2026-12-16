import json
import re
from urllib.parse import quote, urljoin

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

BASE_URL = "https://www.naukri.com"
CARD_SELECTOR = ".srp-jobtuple-wrapper, article.jobTuple"
MIN_JOBS = 4
MAX_PAGES = 3
SHOW_BROWSER = False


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


def parse_api(data: dict) -> list:
    """Parse the JSON from Naukri's internal search API."""
    jobs = []
    for job in data.get("jobDetails") or []:
        info = {p.get("type"): p.get("label") for p in job.get("placeholders") or []}
        link = job.get("jdURL")
        jobs.append({
            "title": job.get("title"),
            "company": job.get("companyName"),
            "experience": info.get("experience"),
            "salary": info.get("salary"),
            "location": info.get("location"),
            "skills": job.get("tagsAndSkills"),
            "link": urljoin(BASE_URL, link) if link else None,
        })
    return jobs


def parse_page(page) -> list:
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
                    .map(li => li.innerText.trim()).join(','),
                link: card.querySelector('a.title')?.href || null
            };
        }).filter(job => job.title)
    """)


def launch_browser(p):
    args = ["--disable-blink-features=AutomationControlled"]
    if not SHOW_BROWSER:
        # Naukri tends to block headless mode, so open a normal window off-screen.
        args.append("--window-position=-32000,-32000")
    options = {"headless": False, "args": args}
    try:
        browser = p.chromium.launch(channel="chrome", **options)
    except PlaywrightError:
        print("Google Chrome not available, using Playwright's Chromium.")
        browser = p.chromium.launch(**options)
    return browser.new_context(viewport={"width": 1280, "height": 800})


def scrape_page(context, url: str) -> list:
    api_jobs = []

    def handle_response(response):
        if "/jobapi/v3/search" in response.url and response.status == 200:
            try:
                api_jobs.extend(parse_api(response.json()))
            except Exception as e:
                print(f"Could not read API response: {e}")

    page = context.new_page()
    page.on("response", handle_response)
    try:
        # "networkidle" often never happens on Naukri because of ad/tracking calls.
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        # With SHOW_BROWSER = True, you have this long to solve a CAPTCHA.
        page.wait_for_selector(CARD_SELECTOR, timeout=45000)
        page.wait_for_timeout(2000)
        return api_jobs + parse_page(page)
    except PlaywrightError as e:
        if api_jobs:
            return api_jobs
        print(f"No jobs loaded: {str(e).splitlines()[0]}")
        try:
            print(f"Page title: {page.title()}")
            page.screenshot(path="debug.png")
            print("Saved debug.png so you can see what Naukri showed.")
            if not SHOW_BROWSER:
                print("If it shows a CAPTCHA, set SHOW_BROWSER = True and run again.")
        except PlaywrightError:
            pass
        return []
    finally:
        page.close()


def scrape_naukri(role: str, location: str, min_jobs: int = MIN_JOBS) -> list:
    if not slugify(role) or not slugify(location):
        raise ValueError("Job role and location cannot be empty.")

    jobs = {}  # keyed by link, which removes duplicates

    with sync_playwright() as p:
        context = launch_browser(p)
        try:
            for page_no in range(1, MAX_PAGES + 1):
                url = build_url(role, location, page_no)
                print(f"Opening {url}")
                before = len(jobs)
                for job in scrape_page(context, url):
                    key=(
                        job.get("link")
                        or(
                            (job.get("titel") or "").strip().lower(),
                            (job.get("company") or "").strip().lower()
                        )
                    )
                    if key and key !=("",""):
                        jobs[key]=job
                if len(jobs) >= min_jobs:
                    break
        finally:
            context.close()

    results = list(jobs.values())
    with open("jobs.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    print(f"Saved {len(results)} jobs to jobs.json")
    if len(results) < min_jobs:
        print(f"Fewer than {min_jobs} jobs found. Try a broader role or a bigger city.")
    return results


if __name__ == "__main__":
    role = input("Enter Job you want: ")
    location = input("Location: ")
    scrape_naukri(role, location)
