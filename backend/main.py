from contextlib import asynccontextmanager
from pathlib import Path
import sys

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
ASSETS_DIR = FRONTEND_DIST / "assets"
INDEX_FILE = FRONTEND_DIST / "index.html"

try:
    from .logging_config import configure_logging, get_logger
except ImportError:
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    from backend.logging_config import configure_logging, get_logger

configure_logging(log_dir=PROJECT_ROOT / "logs")
logger = get_logger("talentroute.app")

try:
    from .api.auth import router as auth_router
    from .api.career import router as career_router
    from .api.job import router as jobs_router
    from .api.jobs_search import router as jobs_search_router
    from .api.redirect import router as redirect_router
    from .db.init_db import init_db
    from .service.career_prediction import load_career_prediction_service
except ImportError:
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    logger.warning(
        "relative_import_fallback",
        project_root=str(PROJECT_ROOT),
    )
    from backend.api.auth import router as auth_router
    from backend.api.career import router as career_router
    from backend.api.job import router as jobs_router
    from backend.api.jobs_search import router as jobs_search_router
    from backend.api.redirect import router as redirect_router
    from backend.db.init_db import init_db
    from backend.service.career_prediction import load_career_prediction_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("app_startup_begin", service="TalentRoute API")
    init_db()
    logger.info("database_initialized")
    app.state.career_predictor = load_career_prediction_service()
    logger.info("career_prediction_service_loaded")
    yield
    logger.info("app_shutdown", service="TalentRoute API")


app = FastAPI(title="TalentRoute API", lifespan=lifespan)
app.include_router(jobs_router)
app.include_router(jobs_search_router)
app.include_router(auth_router)
app.include_router(career_router)
app.include_router(redirect_router)


class HealthResponse(BaseModel):
    status: str
    message: str


class DemoRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)


class DemoResponse(BaseModel):
    accepted: bool
    message: str
    echo: str


@app.get("/api/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    logger.debug("health_check_requested")
    return HealthResponse(status="ok", message="FastAPI is running.")


@app.post("/api/demo", response_model=DemoResponse)
def post_demo(request: DemoRequest) -> DemoResponse:
    logger.info("demo_request_received", text_length=len(request.text))
    return DemoResponse(
        accepted=True,
        message="Demo request received. No data was stored.",
        echo=request.text,
    )


@app.get("/api/{full_path:path}", include_in_schema=False)
def unknown_api_route(full_path: str) -> None:
    logger.warning("unknown_api_route", path=f"/api/{full_path}")
    raise HTTPException(status_code=404, detail=f"Unknown API route: /api/{full_path}")


if ASSETS_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
    logger.info("frontend_assets_mounted", assets_dir=str(ASSETS_DIR))
else:
    logger.warning("frontend_assets_missing", assets_dir=str(ASSETS_DIR))


@app.get("/{full_path:path}", include_in_schema=False)
def serve_frontend(full_path: str) -> FileResponse:
    if full_path == "api" or full_path.startswith("api/"):
        logger.warning("api_prefix_hit_frontend_fallback", path=full_path)
        raise HTTPException(status_code=404, detail="API route not found")
    if not INDEX_FILE.is_file():
        logger.error("frontend_index_missing", index_file=str(INDEX_FILE))
        raise HTTPException(status_code=404, detail="Frontend build not found")
    return FileResponse(INDEX_FILE)


if __name__ == "__main__":
    logger.info("starting_uvicorn", host="127.0.0.1", port=8000, reload=True)
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
