from datetime import datetime

from pydantic import(
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    model_validator,
)

class EmployerProfileCreate(BaseModel):

    company_name: str = Field(
        min_length=2,
        max_length=200
    )

    company_website: HttpUrl | None = None

    industry: str | None = Field(
        default=None,
        max_length=150
    )

    company_size: str | None = Field(
        default=None,
        max_length=50
    )

    location: str | None = Field(
        default=None,
        max_length=150
    )

    description: str | None = None

    logo_url: HttpUrl | None = None

    founded_year: int | None = Field(
        default=None,
        ge=1800,
        le=datetime.now().year
    )

class EmployerProfileUpdate(BaseModel):

    company_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=200
    )

    company_website: HttpUrl | None = None

    industry: str | None = Field(
        default=None,
        max_length=150
    )

    company_size: str | None = Field(
        default=None,
        max_length=50
    )

    location: str | None = Field(
        default=None,
        max_length=150
    )

    description: str | None = None

    logo_url: HttpUrl | None = None

    founded_year: int | None = Field(
        default=None,
        ge=1800,
        le=datetime.now().year
    )

    @model_validator(mode="after")
    def check_fields(self):
        if not self.model_fields_set:
            raise ValueError("Provide at least one field to update.")

        return self

class EmployerProfileResponse(BaseModel):

    user_id:int
    company_name: str
    company_website: HttpUrl | None
    industry: str | None
    company_size: str | None
    location: str | None
    description: str | None
    logo_url: HttpUrl | None
    founded_year: int | None
    created_at: datetime
    updated_at: datetime


    model_config = ConfigDict(from_attributes=True) 