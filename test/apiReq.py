# import requests

# url="https://www.naukri.com"

# job=input("Enter Job you want?")
# location=input("Location of the site?")
# combaine=(f"{job} {location}")

# def replace_text(text:str)->str:
#     return text.replace(" ","-")

# new=replace_text(combaine)

# response=requests.get(f"{url}/{new}")

# print(response)


# from urllib.parse import quote_plus
# import requests
# from bs4 import BeautifulSoup

# base_url = "https://www.naukri.com"

# job = input("Enter Job you want: ").strip()
# location = input("Location: ").strip()


# def to_slug(text: str) -> str:
#   return "-".join(text.lower().split())


# job_slug = to_slug(job)
# loc_slug = to_slug(location)

# # Naukri commonly uses `<job>-jobs-in-<location>` paths
# search_url = f"{base_url}/{job_slug}-jobs-in-{loc_slug}"

# headers = {
#     "User-Agent": (
#         "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
#         "AppleWebKit/537.36 (KHTML, like Gecko) "
#         "Chrome/124.0.0.0 Safari/537.36"
#     ),
#     "Accept-Language": "en-US,en;q=0.9",
# }

# response = requests.get(search_url, headers=headers, timeout=15)
# print("Status:", response.status_code, "| URL:", response.url)

# soup = BeautifulSoup(response.text, "html.parser")

# # Inspect page title first to verify you got a real search page and not a block/challenge page
# print("Page title:", soup.title.string.strip() if soup.title and soup.title.string else "No title")

# # Common job link/title selectors vary over time; inspect actual HTML if empty
# for link in soup.select("a.title")[:10]:
#   title = link.get_text(strip=True)
#   href = link.get("href")
#   print(f"- {title} -> {href}")


# import json
# from playwright.sync_api import sync_playwright

# def scrape_naukri(role: str, location: str):
#     role_slug = role.strip().lower().replace(" ", "-")
#     loc_slug = location.strip().lower().replace(" ", "-")
#     url = f"https://www.naukri.com{role_slug}-jobs-in-{loc_slug}"

#     captured_jobs = []

#     def handle_response(response):
#         # Intercept Naukri's internal job search API JSON
#         if "jobapi/v3/search" in response.url and response.status == 200:
#             try:
#                 data = response.json()
#                 for job in data.get("jobDetails", []):
#                     captured_jobs.append({
#                         "title": job.get("title"),
#                         "company": job.get("companyName"),
#                         "experience": next((p.get("label") for p in job.get("placeholders", []) if p.get("type") == "experience"), None),
#                         "salary": next((p.get("label") for p in job.get("placeholders", []) if p.get("type") == "salary"), None),
#                         "location": next((p.get("label") for p in job.get("placeholders", []) if p.get("type") == "location"), None),
#                         "skills": job.get("tagsAndSkills"),
#                         "link": f"https://www.naukri.com{job.get('jdURL')}" if job.get("jdURL") else None,
#                     })
#             except Exception:
#                 pass

#     with sync_playwright() as p:
#         # Use headless=False and disable automation flag to bypass Akamai
#         browser = p.chromium.launch(
#             headless=False,
#             args=["--disable-blink-features=AutomationControlled"]
#         )
#         context = browser.new_context(
#             user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
#             viewport={"width": 1280, "height": 800}
#         )
#         page = context.new_page()
#         page.on("response", handle_response)

#         page.goto(url, wait_until="networkidle", timeout=30000)
#         page.wait_for_timeout(3000)  # Give XHR responses time to finish
#         browser.close()

#     with open("jobs.json", "w", encoding="utf-8") as f:
#         json.dump(captured_jobs, f, indent=4, ensure_ascii=False)

#     print(f"Saved {len(captured_jobs)} jobs to jobs.json")
#     return captured_jobs

# if __name__ == "__main__":
#     role = input("Enter Job you want: ")
#     location = input("Location: ")
#     scrape_naukri(role, location)



# ChatGPT


import json
import re
from urllib.parse import quote
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def scrape_naukri(role: str, location: str, minimum_jobs: int = 4):

    role_slug = re.sub(r"\s+", "-", role.strip().lower())
    loc_slug = re.sub(r"\s+", "-", location.strip().lower())

    url = (
        f"https://www.naukri.com/"
        f"{quote(role_slug)}-jobs-in-{quote(loc_slug)}"
    )

    captured_jobs = {}
    
    def handle_response(response):
        if "jobapi/v3/search" not in response.url:
            return

        if response.status != 200:
            print(f"[API] HTTP {response.status}")
            return

        try:
            data = response.json()

            jobs = data.get("jobDetails", [])

            for job in jobs:

                job_id = job.get("jobId") or job.get("jdURL")

                if not job_id:
                    continue

                placeholders = {
                    item.get("type"): item.get("label")
                    for item in job.get("placeholders", [])
                }

                jd_url = job.get("jdURL")

                captured_jobs[str(job_id)] = {
                    "title": job.get("title"),
                    "company": job.get("companyName"),
                    "experience": placeholders.get("experience"),
                    "salary": placeholders.get("salary"),
                    "location": placeholders.get("location"),
                    "skills": job.get("tagsAndSkills"),
                    "link": (
                        jd_url if jd_url and jd_url.startswith("http")
                        else f"https://www.naukri.com/{jd_url.lstrip('/')}"
                        if jd_url else None
                    )
                }

            print(f"[API] Captured {len(captured_jobs)} unique jobs")

        except (ValueError, TypeError, AttributeError) as error:
            print(f"[API ERROR] {error}")

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=True
        )

        context = browser.new_context(
            viewport={"width": 1280, "height": 800}
        )

        page = context.new_page()

        page.on("response", handle_response)

        try:
            print(f"\nSearching: {role} in {location}")
            print(f"URL: {url}\n")

            page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=60000
            )

            page.wait_for_timeout(5000)

            # Scroll to trigger dynamically loaded results.
            for attempt in range(8):

                if len(captured_jobs) >= minimum_jobs:
                    break

                page.evaluate(
                    "window.scrollTo(0, document.body.scrollHeight)"
                )

                page.wait_for_timeout(2000)

                print(
                    f"[SCROLL {attempt + 1}] "
                    f"{len(captured_jobs)} jobs collected"
                )

            page.wait_for_timeout(2000)

        except PlaywrightTimeoutError:
            print("[WARNING] Page navigation timed out.")

        except Exception as error:
            print(f"[ERROR] {error}")

        finally:
            browser.close()

    jobs = list(captured_jobs.values())

    # Save results.
    with open("jobs.json", "w", encoding="utf-8") as file:
        json.dump(
            jobs,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== SCRAPING RESULTS ==========")
    print(f"Total jobs: {len(jobs)}")
    print(f"Minimum requested: {minimum_jobs}")

    if len(jobs) >= minimum_jobs:
        print("[SUCCESS] Minimum job target achieved!")
    else:
        print("[WARNING] Could not access enough jobs.")

    print("Saved to jobs.json")

    return jobs


if __name__ == "__main__":

    role = input("Enter job role: ").strip()
    location = input("Enter location: ").strip()

    if role and location:
        scrape_naukri(role, location, minimum_jobs=4)
    else:
        print("Job role and location cannot be empty.")
