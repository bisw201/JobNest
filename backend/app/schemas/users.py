from pydantic import BaseModel, ConfigDict, Field, EmailStr, model_validator
from datetime import datetime
from typing import Literal

class UserCreate(BaseModel):
    name : str = Field(
        min_length=2,
        max_length=100,
        description="Full name of the user"
    )

    email : EmailStr = Field(
        description="users valid email address"
    )

    password : str = Field(
        min_length=8,
        max_length=128,
        description="Account Password of minimum 8 characters."
    )

    role : Literal["candidate", "employer"] = "candidate"


class UserRoleUpdate(BaseModel):
    role : Literal["candidate", "employer"]



class UserUpdate(BaseModel):
    name : str | None = Field(
        default=None,
        min_length=7,
        max_length=100
    )

    email : EmailStr | None = None

    @model_validator(mode="after")
    def check_fields(self):
        if self.name is None and self.email is None:
            raise ValueError("Provide Atleast One Value To Update")

        return self


class UserResponse(BaseModel):
    id : int
    name : str
    email : EmailStr
    role : str
    is_active : bool
    created_at : datetime
    
    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email : EmailStr
    password : str

class Token(BaseModel):
    access_token : str
    token_type : str
    