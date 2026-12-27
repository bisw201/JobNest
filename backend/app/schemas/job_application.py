from typing import Literal
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
)


class JobApplicationCreate(BaseModel):
    cover_letter: str | None = Field(
        default=None,
        max_length=5000,
    )

    resume_url: HttpUrl | None = None

    @field_validator("cover_letter")
    @classmethod
    def validate_cover_letter(cls, value):
        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("Cover letter cannot be empty.")

        return value


class JobApplicationUpdate(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, value):
        allowed_statuses = {
            "pending",
            "reviewing",
            "shortlisted",
            "rejected",
            "accepted",
        }

        value = value.strip().lower()

        if value not in allowed_statuses:
            raise ValueError("Invalid application status.")

        return value


class JobApplicationResponse(BaseModel):
    id: int
    candidate_id: int
    job_id: int
    cover_letter: str | None
    resume_url: str | None
    status: str
    applied_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobApplicationStatusUpdate(BaseModel):
    status: Literal[
        "pending",
        "reviewing",
        "shortlisted",
        "rejected",
        "accepted",
    ]