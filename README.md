# TalentRoute

**An AI-powered early-career internship and job discovery platform.**

TalentRoute helps students and fresh graduates figure out where they fit in the job market. Users enter their skills and certifications, get matched to relevant career paths and industries via a custom PyTorch neural network, and instantly pull live job openings for those roles.

![TalentRoute Preview](https://github.com/user-attachments/assets/e94ef150-c83b-43e9-928d-d96869287d76)

---

## The Problem It Solves

Students often know *what* skills they have learned in college, but struggle to map those skills to actual job titles—and then have to manually dig through job boards to find relevant openings. TalentRoute combines **skill-based career prediction** with **real-time job discovery** in a single platform.

## Key Features

- **AI Career & Industry Matching:** Predicts the most suitable career track and industry domain using a custom multi-output PyTorch neural network trained on skill, tool, and certification data.
- **Live Job Discovery:** Fetches real-time job listings from Naukri based on the user's predicted role and preferred location, served directly without relying on stale static datasets.
- **User Accounts & Authentication:** Secure registration and login flow powered by FastAPI, JWT tokens, and PostgreSQL.
- **Responsive Web Interface:** Clean, mobile-friendly frontend built with React and Vite for seamless navigation across desktop and mobile.
- **Production Deployment:** Packaged and deployed as a single unified web service on Render.

## Tech Stack

- **Frontend:** React 19, Vite 8, JavaScript
- **Backend & API:** Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy, PostgreSQL
- **Machine Learning & Data:** PyTorch, Polars, Pandas, NumPy, scikit-learn, Joblib
- **Automation & Scraping:** Playwright (for live job retrieval)
- **Deployment:** Render

## How It Works

1. **Profile Input:** A user signs in and submits their technical skills, soft skills, and tools/certifications.
2. **ML Inference:** The FastAPI backend encodes the inputs and runs them through a trained multi-output PyTorch model to recommend a career path and industry.
3. **Live Search:** Using the recommended role and the user's chosen location, the backend triggers a live Playwright search to return current, relevant openings.

## Project Status

- **Live & Working:** Responsive UI, user authentication (register/login), PyTorch career prediction endpoint, live Naukri job search, and full-stack deployment on Render.
- **Next Steps:** Expanding model inputs to incorporate academic course/branch data and adding saved jobs/bookmarks for logged-in users.

## License

All rights reserved. This repository is showcased for portfolio and evaluation purposes only. Please do not reuse or distribute without permission.
