
from datetime import date, datetime
from typing import Literal
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


ALLOWED_JOB_TYPES = {
    "full_time",
    "part_time",
    "contract",
    "internship",
    "remote",
}

ALLOWED_EXPERIENCE_LEVELS = {
    "fresher",
    "entry_level",
    "mid_level",
    "senior_level",
    "executive",
}

ALLOWED_JOB_STATUSES = {
    "draft",
    "published",
    "closed",
}


class JobPostingCreate(BaseModel):

    title: str = Field(min_length=3, max_length=200)

    description: str = Field(min_length=20)

    requirements: str | None = None

    location: str | None = Field(default=None, max_length=150)

    job_type: str

    experience_level: str | None = None

    salary_min: int | None = Field(default=None, ge=0)

    salary_max: int | None = Field(default=None, ge=0)

    application_deadline: date | None = None

    @field_validator("title", "description")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value

    @field_validator("job_type")
    @classmethod
    def validate_job_type(cls, value: str) -> str:
        value = value.strip().lower()

        if value not in ALLOWED_JOB_TYPES:
            raise ValueError("Invalid job type.")

        return value

    @field_validator("experience_level")
    @classmethod
    def validate_experience_level(cls, value: str | None):
        if value is not None:
            value = value.strip().lower()

            if value not in ALLOWED_EXPERIENCE_LEVELS:
                raise ValueError("Invalid experience level.")

        return value

    @model_validator(mode="after")
    def validate_salary_range(self):

        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValueError(
                "Maximum salary cannot be lower than minimum salary."
            )

        return self

    @field_validator("application_deadline")
    @classmethod
    def validate_deadline(cls, value: date | None):

        if value is not None and value < date.today():
            raise ValueError(
                "Application deadline cannot be in the past."
            )

        return value


class JobPostingUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200
    )

    description: str | None = Field(
        default=None,
        min_length=20
    )

    requirements: str | None = None

    location: str | None = Field(
        default=None,
        max_length=150
    )

    job_type: str | None = None

    experience_level: str | None = None

    salary_min: int | None = Field(default=None, ge=0)

    salary_max: int | None = Field(default=None, ge=0)

    application_deadline: date | None = None

    status: str | None = None

    @field_validator("title", "description")
    @classmethod
    def validate_text(cls, value: str | None):

        if value is not None:
            value = value.strip()

            if not value:
                raise ValueError("This field cannot be empty.")

        return value

    @field_validator("job_type")
    @classmethod
    def validate_job_type(cls, value: str | None):

        if value is not None:
            value = value.strip().lower()

            if value not in ALLOWED_JOB_TYPES:
                raise ValueError("Invalid job type.")

        return value

    @field_validator("experience_level")
    @classmethod
    def validate_experience_level(cls, value: str | None):

        if value is not None:
            value = value.strip().lower()

            if value not in ALLOWED_EXPERIENCE_LEVELS:
                raise ValueError("Invalid experience level.")

        return value

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str | None):

        if value is not None:
            value = value.strip().lower()

            if value not in ALLOWED_JOB_STATUSES:
                raise ValueError("Invalid job status.")

        return value

    @field_validator("application_deadline")
    @classmethod
    def validate_deadline(cls, value: date | None):

        if value is not None and value < date.today():
            raise ValueError(
                "Application deadline cannot be in the past."
            )

        return value

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "Provide at least one field to update."
            )

        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValueError(
                "Maximum salary cannot be lower than minimum salary."
            )

        return self


class JobPostingResponse(BaseModel):

    id: int
    employer_id: int
    title: str
    description: str
    requirements: str | None
    location: str | None
    job_type: str
    experience_level: str | None
    salary_min: int | None
    salary_max: int | None
    application_deadline: date | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminJobStatusUpdate(BaseModel):
    status: Literal["published", "closed"]



class PaginatedJobResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[JobPostingResponse]
