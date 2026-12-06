from pydantic import BaseModel, ConfigDict, Field, model_validator
from datetime import datetime

class CandidateProfileCreate(BaseModel):
    phone: str| None = Field(default=None, max_length=20)
    location: str| None = Field(default=None, max_length=150)
    headline: str | None = Field(default=None, max_length=200)
    bio: str | None = None
    skills: list[str] | None = None
    experience_years: int | None = Field(default=None, ge=0)
    resume_url: str | None = Field(default=None, max_length=500)
    linkedin_url: str | None = Field(default=None, max_length=500)
    github_url: str | None = Field(default=None, max_length=500)
    portfolio_url: str | None = Field(default=None, max_length=500)

class CandidateProfileResponse(BaseModel):
    user_id : int
    phone : str | None
    location : str | None
    headline : str | None
    bio : str | None
    skills : list[str] | None
    experience_years : int | None
    resume_url : str | None
    linkedin_url : str | None
    github_url : str | None
    portfolio_url : str | None
    created_at : datetime
    updated_at : datetime


    model_config = ConfigDict(from_attributes=True)

class CandidateProfileUpdate(BaseModel):

    phone: str | None = Field(default=None, max_length=20)

    location: str | None = Field(default=None, max_length=150)

    headline: str | None = Field(default=None, max_length=200)

    bio: str | None = None

    skills: list[str] | None = None

    experience_years: int | None = Field(default=None, ge=0)

    resume_url: str | None = Field(default=None, max_length=500)

    linkedin_url: str | None = Field(default=None, max_length=500)

    github_url: str | None = Field(default=None, max_length=500)

    portfolio_url: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set:
            raise ValueError("Provide atleast one value to update.")

        return self

