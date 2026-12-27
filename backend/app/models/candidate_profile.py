from datetime import datetime

from sqlalchemy import (
    DateTime,
    Integer,
    String,
    func,
    ForeignKey,
    JSON,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

class CandidateProfile(Base):

    __tablename__ = "candidate_profiles"

    user_id : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        primary_key=True,
    )

    phone : Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    location : Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    headline : Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    bio : Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    skills : Mapped[list[str] | None] = mapped_column(
        JSON,
        nullable=True
    )

    experience_years : Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    resume_url : Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    linkedin_url : Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    github_url : Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    portfolio_url : Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )


    user : Mapped["User"] = relationship(
        back_populates="candidate_profile"
    )

    applications: Mapped[list["JobApplication"]] = relationship(
        back_populates="candidate",
        cascade="all, delete-orphan",
    )

    saved_jobs: Mapped[list["SavedJob"]] = relationship(
        back_populates="candidate",
        cascade="all, delete-orphan",
    )