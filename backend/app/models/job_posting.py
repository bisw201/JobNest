from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class JobPosting(Base):

    __tablename__ = "job_postings"

    __table_args__ = (
        CheckConstraint(
            "salary_min IS NULL OR salary_min >= 0",
            name="ck_job_postings_salary_min_nonnegative"
        ),
        CheckConstraint(
            "salary_max IS NULL OR salary_max >= 0",
            name="ck_job_postings_salary_max_nonnegative",
        ),
        CheckConstraint(
            "salary_min IS NULL OR salary_max IS NULL "
            "OR salary_max >= salary_min",
            name="ck_job_postings_salary_range",
        ),
        CheckConstraint(
            "status IN ('draft', 'published', 'closed')",
            name="ck_job_postings_status",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    employer_id: Mapped[int] = mapped_column(
        ForeignKey("employer_profiles.user_id"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    requirements: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    job_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    experience_level: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    salary_min: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    salary_max: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    application_deadline: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="draft",
        server_default="draft",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    applications: Mapped[list["JobApplication"]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
    )

    employer: Mapped["EmployerProfile"] = relationship(
        back_populates="job_postings"
    )

    saved_by: Mapped[list["SavedJob"]] = relationship(
        back_populates="job",
        cascade="all, delete-orphan",
    )



