from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.auth_schema import (
    CaregiverRegisterRequest,
    CaregiverLoginRequest,
    CreatePatientRequest,
    PatientLoginRequest,
    AuthTokenResponse,
    UserResponse,
)
from app.services import auth_service
from app.core.security import create_access_token
from app.models.user_model import User


def register_caregiver(payload: CaregiverRegisterRequest, db: Session) -> AuthTokenResponse:
    if auth_service.get_user_by_email(db, payload.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered",
        )
    user = auth_service.create_caregiver(db, payload.full_name, payload.email, payload.password)
    token = create_access_token({"sub": user.id, "role": user.role})
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


def login_caregiver(payload: CaregiverLoginRequest, db: Session) -> AuthTokenResponse:
    user = auth_service.authenticate_caregiver(db, payload.email, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    token = create_access_token({"sub": user.id, "role": user.role})
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


def create_patient(payload: CreatePatientRequest, caregiver: User, db: Session) -> UserResponse:
    patient = auth_service.create_linked_patient(
        db=db,
        caregiver_id=caregiver.id,
        full_name=payload.full_name,
        pin=payload.pin,
        relationship_label=payload.relationship_label,
    )
    return UserResponse.model_validate(patient)


def login_patient(payload: PatientLoginRequest, db: Session) -> AuthTokenResponse:
    patient = auth_service.authenticate_patient(db, payload.access_code, payload.pin)
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access code or PIN",
        )
    token = create_access_token({"sub": patient.id, "role": patient.role})
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(patient))


def get_profile(current_user: User, db: Session) -> dict:
    data = UserResponse.model_validate(current_user).model_dump()
    if current_user.role == "caregiver":
        data["linked_patients"] = auth_service.get_linked_patients(db, current_user.id)
    return data
