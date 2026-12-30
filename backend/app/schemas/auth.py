from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


class ResearcherRegisterRequest(BaseModel):
    fullName: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    institutionName: str = Field(..., min_length=2, max_length=200)
    department: str = Field(..., min_length=2, max_length=150)
    researchArea: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    confirmPassword: str = Field(..., min_length=8, max_length=128)

    @field_validator("fullName", "institutionName", "department", "researchArea")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Field must contain at least 2 non-whitespace characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()

    @model_validator(mode="after")
    def passwords_match(self) -> "ResearcherRegisterRequest":
        if self.password != self.confirmPassword:
            raise ValueError("Password and confirmPassword must match.")
        return self


class ResearcherLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class ResearcherProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    fullName: str
    email: str
    institutionName: str
    department: str
    researchArea: str
    role: str = "researcher"
    createdAt: datetime


class AuthResponse(BaseModel):
    token: str
    tokenType: str = "bearer"
    expiresAt: datetime
    user: ResearcherProfileResponse
    isMock: bool = False
    message: str


class LogoutResponse(BaseModel):
    message: str
