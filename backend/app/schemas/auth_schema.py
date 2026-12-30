from pydantic import BaseModel, EmailStr, Field


class CaregiverRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6)


class CaregiverLoginRequest(BaseModel):
    email: EmailStr
    password: str


class CreatePatientRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    pin: str = Field(..., min_length=4, max_length=4, pattern=r"^\d{4}$")
    relationship_label: str = Field(default="Family", max_length=60)


class PatientLoginRequest(BaseModel):
    access_code: str = Field(..., min_length=4, max_length=12)
    pin: str = Field(..., min_length=4, max_length=4, pattern=r"^\d{4}$")


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: str | None = None
    role: str
    access_code: str | None = None

    model_config = {"from_attributes": True}


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
