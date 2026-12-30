from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.auth_schema import (
    CaregiverRegisterRequest,
    CaregiverLoginRequest,
    CreatePatientRequest,
    PatientLoginRequest,
    AuthTokenResponse,
    UserResponse,
)
from app.controllers import auth_controller
from app.utils.dependencies import get_current_user, require_caregiver
from app.models.user_model import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthTokenResponse)
def register_caregiver(payload: CaregiverRegisterRequest, db: Session = Depends(get_db)):
    return auth_controller.register_caregiver(payload, db)


@router.post("/login", response_model=AuthTokenResponse)
def login_caregiver(payload: CaregiverLoginRequest, db: Session = Depends(get_db)):
    return auth_controller.login_caregiver(payload, db)


@router.post("/create-patient", response_model=UserResponse)
def create_patient(
    payload: CreatePatientRequest,
    caregiver: User = Depends(require_caregiver),
    db: Session = Depends(get_db),
):
    return auth_controller.create_patient(payload, caregiver, db)


@router.post("/patient-login", response_model=AuthTokenResponse)
def login_patient(payload: PatientLoginRequest, db: Session = Depends(get_db)):
    return auth_controller.login_patient(payload, db)


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return auth_controller.get_profile(current_user, db)
