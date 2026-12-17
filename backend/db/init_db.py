from backend.db.base import Base
from backend.db.connection import engine
from backend.models import user  # noqa: F401 - register SQLAlchemy models


def init_db() -> None:
    Base.metadata.create_all(bind=engine)