from pathlib import Path
from typing import Any

import joblib
import numpy as np
import torch
from sklearn.preprocessing import LabelEncoder, MultiLabelBinarizer
from torch import nn

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FEATURE_ENCODERS = ("core_skills", "soft_skills", "tools_certifications")


class CareerPredictor(nn.Module):
    def __init__(self, input_dim: int, num_careers: int, num_industries: int):
        super().__init__()
        self.shared_layers = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.35),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.25),
        )
        self.head_career = nn.Linear(64, num_careers)
        self.head_industry = nn.Linear(64, num_industries)

    def forward(self, features: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        shared_features = self.shared_layers(features)
        return self.head_career(shared_features), self.head_industry(shared_features)


class CareerPredictionService:
    def __init__(
        self,
        model: CareerPredictor,
        encoders: dict[str, Any],
    ):
        self.model = model
        self.encoders = encoders

    def predict(
        self,
        technical_skills: list[str],
        soft_skills: list[str],
        tools_certifications: list[str],
    ) -> dict[str, object]:
        submitted_skills = {
            "core_skills": technical_skills,
            "soft_skills": soft_skills,
            "tools_certifications": tools_certifications,
        }
        encoded_features = []
        recognized_count = 0
        unrecognized_skills = []

        for encoder_name in FEATURE_ENCODERS:
            encoder: MultiLabelBinarizer = self.encoders["mlbs"][encoder_name]
            known_skills = {
                str(skill).casefold(): str(skill)
                for skill in encoder.classes_
            }
            recognized_skills = []
            for skill in submitted_skills[encoder_name]:
                normalized_skill = skill.strip().casefold()
                if not normalized_skill:
                    continue
                recognized_skill = known_skills.get(normalized_skill)
                if recognized_skill:
                    recognized_skills.append(recognized_skill)
                else:
                    unrecognized_skills.append(skill.strip())
            recognized_skills = list(dict.fromkeys(recognized_skills))
            recognized_count += len(recognized_skills)
            encoded_features.append(encoder.transform([recognized_skills])[0])

        if recognized_count == 0:
            raise ValueError(
                "No submitted skills match the model vocabulary. Try skills such as "
                "Python, SQL, Communication, or Git."
            )

        feature_vector = np.concatenate(encoded_features).astype(np.float32, copy=False)
        with torch.inference_mode():
            career_logits, industry_logits = self.model(
                torch.from_numpy(feature_vector).unsqueeze(0)
            )
            career_probabilities = torch.softmax(career_logits, dim=1)[0]
            industry_probabilities = torch.softmax(industry_logits, dim=1)[0]
            career_indices = torch.topk(
                career_probabilities,
                k=min(3, career_probabilities.numel()),
            ).indices.tolist()
            industry_index = int(torch.argmax(industry_probabilities).item())

        career_encoder: LabelEncoder = self.encoders["career"]
        industry_encoder: LabelEncoder = self.encoders["industry"]
        careers = [str(career_encoder.classes_[index]) for index in career_indices]
        industry = str(industry_encoder.classes_[industry_index])

        return {
            "career": careers[0],
            "predicted_career": careers[0],
            "alternatives": careers[1:],
            "industry_domain": industry,
            "confidence": round(float(career_probabilities[career_indices[0]]) * 100, 1),
            "unrecognized_skills": list(dict.fromkeys(unrecognized_skills)),
            "explanation": (
                "Prediction is based on recognized skills submitted in the form. "
                "Graduation course and branch are not model inputs."
            ),
        }


def load_career_prediction_service() -> CareerPredictionService:
    model_path = PROJECT_ROOT / "model" / "internmatch_model.pth"
    encoder_path = PROJECT_ROOT / "model" / "internmatch_encoders.joblib"

    if not model_path.is_file() or not encoder_path.is_file():
        raise FileNotFoundError(
            "Career model files are missing. Expected internmatch_model.pth and "
            "internmatch_encoders.joblib in the model directory."
        )

    checkpoint = torch.load(model_path, map_location="cpu", weights_only=True)
    if not isinstance(checkpoint, dict):
        raise RuntimeError("The career model checkpoint has an invalid format.")

    encoders = joblib.load(encoder_path)
    if not isinstance(encoders, dict):
        raise RuntimeError("The career encoder file has an invalid format.")

    mlbs = encoders.get("mlbs")
    career_encoder = encoders.get("career")
    industry_encoder = encoders.get("industry")
    state_dict = checkpoint.get("model_state_dict")
    input_dim = checkpoint.get("input_dim")
    num_careers = checkpoint.get("num_careers")
    num_industries = checkpoint.get("num_industries")

    if (
        not isinstance(mlbs, dict)
        or any(name not in mlbs for name in FEATURE_ENCODERS)
        or not isinstance(career_encoder, LabelEncoder)
        or not isinstance(industry_encoder, LabelEncoder)
        or not isinstance(state_dict, dict)
        or not isinstance(input_dim, int)
        or not isinstance(num_careers, int)
        or not isinstance(num_industries, int)
    ):
        raise RuntimeError("The career model and encoder files are incompatible.")

    expected_input_dim = sum(len(mlbs[name].classes_) for name in FEATURE_ENCODERS)
    if (
        input_dim != expected_input_dim
        or num_careers != len(career_encoder.classes_)
        or num_industries != len(industry_encoder.classes_)
    ):
        raise RuntimeError("The career model dimensions do not match its encoders.")

    model = CareerPredictor(input_dim, num_careers, num_industries)
    model.load_state_dict(state_dict)
    model.eval()

    return CareerPredictionService(model, encoders)
