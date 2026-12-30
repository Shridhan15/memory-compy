import secrets
import string
from sqlalchemy.orm import Session
from app.models.user_model import User, CaregiverPatientLink
from app.core.security import hash_secret, verify_secret


def _generate_access_code(length: int = 6) -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email.lower()).first()


def create_caregiver(db: Session, full_name: str, email: str, password: str) -> User:
    user = User(
        full_name=full_name,
        email=email.lower(),
        password_hash=hash_secret(password),
        role="caregiver",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_caregiver(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    if not user or user.role != "caregiver" or not user.password_hash:
        return None
    if not verify_secret(password, user.password_hash):
        return None
    return user


def create_linked_patient(
    db: Session, caregiver_id: str, full_name: str, pin: str, relationship_label: str
) -> User:
    code = _generate_access_code()
    while db.query(User).filter(User.access_code == code).first():
        code = _generate_access_code()

    patient = User(
        full_name=full_name,
        role="patient",
        access_code=code,
        pin_hash=hash_secret(pin),
    )
    db.add(patient)
    db.flush()

    link = CaregiverPatientLink(
        caregiver_id=caregiver_id,
        patient_id=patient.id,
        relationship_label=relationship_label,
        is_primary=True,
    )
    db.add(link)
    db.commit()
    db.refresh(patient)
    return patient


def authenticate_patient(db: Session, access_code: str, pin: str) -> User | None:
    patient = db.query(User).filter(User.access_code == access_code.upper()).first()
    if not patient or patient.role != "patient" or not patient.pin_hash:
        return None
    if not verify_secret(pin, patient.pin_hash):
        return None
    return patient


def get_linked_patients(db: Session, caregiver_id: str) -> list[dict]:
    links = (
        db.query(CaregiverPatientLink)
        .filter(CaregiverPatientLink.caregiver_id == caregiver_id)
        .all()
    )
    return [
        {
            "id": link.patient.id,
            "full_name": link.patient.full_name,
            "access_code": link.patient.access_code,
            "relationship_label": link.relationship_label,
        }
        for link in links
    ]
