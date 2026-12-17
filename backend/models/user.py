from datetime import datetime, timezone
from sqlalchemy import String, Integer, DateTime
from backend.db.base import Base
from sqlalchemy.orm import Mapped, mapped_column

class User(Base):
    __tablename__="user"

    # Primary Key
    id:Mapped[int]=mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    username:Mapped[str]=mapped_column(
        String(100),
        unique=False,
        nullable=False,
        index=True
    )

    email:Mapped[str]=mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    hashed_password:Mapped[str]=mapped_column(
        String(255),
        nullable=False
    )

    created_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        default=lambda:datetime.now(timezone.utc),
        nullable=False
    )


    def __repr__(self):
        return f"<User(id={self.id},username={self.email})>"