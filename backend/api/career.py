from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from backend.service.career_prediction import CareerPredictionService

router = APIRouter(prefix="/api/career", tags=["Career"])


class CareerPredictionRequest(BaseModel):
    graduation_course: str = Field(min_length=1, max_length=100)
    branch: str = Field(min_length=1, max_length=150)
    technical_skills: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    tools_certifications: list[str] = Field(default_factory=list)


@router.post("/predict")
def predict_career(
    data: CareerPredictionRequest,
    request: Request,
) -> dict[str, object]:
    predictor: CareerPredictionService = request.app.state.career_predictor

    try:
        return predictor.predict(
            technical_skills=data.technical_skills,
            soft_skills=data.soft_skills,
            tools_certifications=data.tools_certifications,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
