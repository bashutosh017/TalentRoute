use axum::{Json, Router, extract::Query, http::StatusCode, routing::get};
use scraper::{ElementRef, Html, Selector};
use serde::{Deserialize, Serialize};
use std::{collections::HashMap, env, net::SocketAddr};

const BASE_URL: &str = "https://www.naukri.com";
const MIN_JOBS: usize = 4;
const MAX_PAGES: usize = 3;

#[derive(Debug, Deserialize)]
struct SearchParams {
    role: String,
    location: String,
    #[serde(default = "default_min_jobs")]
    min_jobs: usize,
}

fn default_min_jobs() -> usize {
    MIN_JOBS
}

#[derive(Debug, Clone, Serialize, PartialEq, Eq)]
struct Job {
    title: Option<String>,
    company: Option<String>,
    experience: Option<String>,
    salary: Option<String>,
    location: Option<String>,
    skills: Vec<String>,
    link: Option<String>,
}

#[derive(Debug, Serialize)]
struct SearchResponse {
    total: usize,
    jobs: Vec<Job>,
    source: String,
}

#[derive(Debug, Deserialize)]
struct AdzunaResponse {
    results: Option<Vec<AdzunaJob>>,
}

#[derive(Debug, Deserialize)]
struct AdzunaJob {
    title: Option<String>,
    company: Option<AdzunaCompany>,
    salary_min: Option<f64>,
    location: Option<AdzunaLocation>,
    redirect_url: Option<String>,
}

#[derive(Debug, Deserialize)]
struct AdzunaCompany {
    display_name: Option<String>,
}

#[derive(Debug, Deserialize)]
struct AdzunaLocation {
    display_name: Option<String>,
}

fn slugify(text: &str) -> String {
    let text = text
        .trim()
        .to_lowercase()
        .replace("c++", "c plus plus")
        .replace("c#", "c sharp")
        .replace(".net", " dot net");

    let mut result = String::new();
    let mut separator = false;
    for character in text.chars() {
        if character.is_ascii_alphanumeric() {
            if separator && !result.is_empty() {
                result.push('-');
            }
            result.push(character);
            separator = false;
        } else {
            separator = true;
        }
    }
    result
}

fn build_naukri_url(role: &str, location: &str, page_no: usize) -> String {
    let role_slug = slugify(role);
    let location_slug = slugify(location);
    let mut path = format!("{role_slug}-jobs-in-{location_slug}");
    if page_no > 1 {
        path.push_str(&format!("-{page_no}"));
    }

    let mut query = url::form_urlencoded::Serializer::new(String::new());
    query.append_pair("k", role.trim());
    query.append_pair("l", location.trim());
    format!("{BASE_URL}/{path}?{}", query.finish())
}

fn clean_text(element: Option<ElementRef>) -> Option<String> {
    element
        .map(|item| item.text().collect::<String>().trim().to_owned())
        .filter(|text| !text.is_empty())
}

fn parse_naukri_page(html: &str) -> Vec<Job> {
    let document = Html::parse_document(html);
    let cards = Selector::parse(".srp-jobtuple-wrapper, article.jobTuple").unwrap();
    let title = Selector::parse("a.title").unwrap();
    let company = Selector::parse("a.comp-name").unwrap();
    let experience = Selector::parse(".expwdth").unwrap();
    let salary = Selector::parse(".sal-wrap span[title], .sal").unwrap();
    let location = Selector::parse(".locWdth").unwrap();
    let skill = Selector::parse("ul.tags-gt li").unwrap();

    document
        .select(&cards)
        .filter_map(|card| {
            let title_value = clean_text(card.select(&title).next());
            let title_value = title_value?;

            let link = card
                .select(&title)
                .next()
                .and_then(|item| item.value().attr("href"))
                .map(|link| {
                    if link.starts_with("http") {
                        link.to_owned()
                    } else {
                        format!("{BASE_URL}{link}")
                    }
                });
            let skills = card
                .select(&skill)
                .filter_map(|element| clean_text(Some(element)))
                .collect();

            Some(Job {
                title: Some(title_value),
                company: clean_text(card.select(&company).next()),
                experience: clean_text(card.select(&experience).next()),
                salary: clean_text(card.select(&salary).next()),
                location: clean_text(card.select(&location).next()),
                skills,
                link,
            })
        })
        .collect()
}

fn job_key(job: &Job) -> String {
    if let Some(link) = &job.link {
        link.clone()
    } else {
        format!(
            "{}|{}",
            job.title.as_deref().unwrap_or("").trim().to_lowercase(),
            job.company.as_deref().unwrap_or("").trim().to_lowercase()
        )
    }
}

async fn search_naukri(
    client: &reqwest::Client,
    role: &str,
    location: &str,
    min_jobs: usize,
) -> Result<Vec<Job>, String> {
    let mut jobs: HashMap<String, Job> = HashMap::new();

    for page_no in 1..=MAX_PAGES {
        let url = build_naukri_url(role, location, page_no);
        let response = client
            .get(&url)
            .header(
                reqwest::header::USER_AGENT,
                "Mozilla/5.0 (compatible; TalentRoute/1.0)",
            )
            .send()
            .await
            .map_err(|error| error.to_string())?;

        if matches!(response.status(), status if status.as_u16() == 403 || status.as_u16() == 429) {
            return Err(format!(
                "Naukri denied the automated search (HTTP {}).",
                response.status()
            ));
        }
        if response.status().is_server_error() || response.status().is_client_error() {
            return Err(format!("Naukri responded with HTTP {}.", response.status()));
        }

        let html = response.text().await.map_err(|error| error.to_string())?;
        for job in parse_naukri_page(&html) {
            let key = job_key(&job);
            if !key.is_empty() && key != "|" {
                jobs.entry(key).or_insert(job);
            }
        }

        if jobs.len() >= min_jobs.max(MIN_JOBS) {
            break;
        }
    }

    if jobs.is_empty() {
        Err("Naukri did not return job listings; the live search may be blocked.".to_owned())
    } else {
        Ok(jobs.into_values().collect())
    }
}

async fn search_adzuna(
    client: &reqwest::Client,
    role: &str,
    location: &str,
    limit: usize,
) -> Result<Vec<Job>, String> {
    let app_id = env::var("ADZUNA_APP_ID")
        .map_err(|_| "Set ADZUNA_APP_ID for Adzuna fallback.".to_owned())?;
    let app_key = env::var("ADZUNA_APP_KEY")
        .map_err(|_| "Set ADZUNA_APP_KEY for Adzuna fallback.".to_owned())?;
    let limit = limit.to_string();

    let response = client
        .get("https://api.adzuna.com/v1/api/jobs/in/search/1")
        .query(&[
            ("app_id", app_id.as_str()),
            ("app_key", app_key.as_str()),
            ("what", role),
            ("where", location),
            ("results_per_page", limit.as_str()),
        ])
        .send()
        .await
        .map_err(|error| format!("Adzuna request failed: {error}"))?;
    if !response.status().is_success() {
        return Err(format!("Adzuna responded with HTTP {}.", response.status()));
    }

    let data: AdzunaResponse = response
        .json()
        .await
        .map_err(|error| format!("Adzuna response was invalid: {error}"))?;

    Ok(data
        .results
        .unwrap_or_default()
        .into_iter()
        .map(|job| Job {
            title: job.title,
            company: job.company.and_then(|company| company.display_name),
            experience: None,
            salary: job.salary_min.map(|salary| format!("{salary:.0}")),
            location: job.location.and_then(|location| location.display_name),
            skills: Vec::new(),
            link: job.redirect_url,
        })
        .collect())
}

async fn health() -> &'static str {
    "ok"
}

#[axum::debug_handler]
async fn search(
    Query(params): Query<SearchParams>,
) -> Result<Json<SearchResponse>, (StatusCode, String)> {
    if slugify(&params.role).is_empty() || slugify(&params.location).is_empty() {
        return Err((
            StatusCode::UNPROCESSABLE_ENTITY,
            "Job role and location cannot be empty.".to_owned(),
        ));
    }
    let min_jobs = params.min_jobs.clamp(1, 20);
    let client = reqwest::Client::builder()
        .timeout(std::time::Duration::from_secs(30))
        .build()
        .map_err(|error| (StatusCode::BAD_GATEWAY, error.to_string()))?;

    match search_naukri(&client, &params.role, &params.location, min_jobs).await {
        Ok(jobs) => Ok(Json(SearchResponse {
            total: jobs.len(),
            jobs,
            source: "live".to_owned(),
        })),
        Err(naukri_error) => {
            match search_adzuna(&client, &params.role, &params.location, min_jobs).await {
                Ok(jobs) => Ok(Json(SearchResponse {
                    total: jobs.len(),
                    jobs,
                    source: "adzuna".to_owned(),
                })),
                Err(adzuna_error) => Err((
                    StatusCode::BAD_GATEWAY,
                    format!("{naukri_error} {adzuna_error}"),
                )),
            }
        }
    }
}

#[tokio::main]
async fn main() {
    let app = Router::new()
        .route("/health", get(health))
        .route("/api/jobs/search", get(search));

    let port = env::var("JOB_SEARCH_PORT")
        .ok()
        .and_then(|value| value.parse::<u16>().ok())
        .unwrap_or(3001);
    let address = SocketAddr::from(([0, 0, 0, 0], port));
    let listener = tokio::net::TcpListener::bind(address).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn slugifies_special_names() {
        assert_eq!(slugify("C++ Developer"), "c-plus-plus-developer");
        assert_eq!(slugify("C# Developer"), "c-sharp-developer");
    }

    #[test]
    fn parses_naukri_cards() {
        let html = r#"
            <article class="jobTuple">
                <a class="title" href="/job-listings-python-123">Python Developer</a>
                <a class="comp-name">Example Inc</a>
                <span class="expwdth">0-2 Yrs</span>
                <span class="locWdth">Bhubaneswar</span>
                <span class="sal">3-5 LPA</span>
                <ul class="tags-gt"><li>Python</li><li>SQL</li></ul>
            </article>
        "#;
        let jobs = parse_naukri_page(html);
        assert_eq!(jobs.len(), 1);
        assert_eq!(jobs[0].title.as_deref(), Some("Python Developer"));
        assert_eq!(jobs[0].skills, vec!["Python", "SQL"]);
    }

    #[test]
    fn builds_paged_url() {
        let url = build_naukri_url("Python Developer", "Bhubaneswar", 2);
        assert!(url.contains("python-developer-jobs-in-bhubaneswar-2"));
        assert!(url.contains("k=Python+Developer"));
    }
}
