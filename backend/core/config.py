import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]

for env_file in (
    BASE_DIR.parent / ".env",
    BASE_DIR / ".env",
    BASE_DIR / "app" / ".env",
):
    load_dotenv(env_file)


def _normalize_database_url(url: str) -> str:
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    return url


class Settings:
    APP_NAME = os.getenv("APP_NAME", "TalentRoute")
    APP_VERSION = os.getenv("APP_VERSION", "V1.0")
    DATABASE_URL = _normalize_database_url(
        os.getenv(
            "DATABASE_URL",
            f"sqlite:///{(BASE_DIR / 'talentroute.db').as_posix()}",
        )
    )
    SECRET_KEY = os.getenv("SECRET_KEY", "talentroute-development-only-secret")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MIN = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )


settings = Settings()