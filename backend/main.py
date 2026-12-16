from pathlib import Path
import uvicorn

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"
ASSETS_DIR = FRONTEND_DIST / "assets"
INDEX_FILE = FRONTEND_DIST / "index.html"

app = FastAPI(title="TalentRoute API")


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
    return HealthResponse(status="ok", message="FastAPI is running.")


@app.post("/api/demo", response_model=DemoResponse)
def post_demo(request: DemoRequest) -> DemoResponse:
    return DemoResponse(
        accepted=True,
        message="Demo request received. No data was stored.",
        echo=request.text,
    )


@app.get("/api/{full_path:path}", include_in_schema=False)
def unknown_api_route(full_path: str) -> None:
    raise HTTPException(status_code=404, detail=f"Unknown API route: /api/{full_path}")


app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
def serve_frontend(full_path: str) -> FileResponse:
    if full_path == "api" or full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API route not found")
    return FileResponse(INDEX_FILE)

if __name__=="__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)