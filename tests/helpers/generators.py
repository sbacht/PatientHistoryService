from uuid6 import uuid7 #126

from sqlalchemy.orm import Session

from src.app import models
from src.app.core.security import get_password_hash
from tests.conftest import fake


def create_user(db: Session, is_super_user: bool = False) -> models.User:
    _user = models.User(
        name=fake.name(),
        username=fake.user_name(),
        email=fake.email(),
        hashed_password=get_password_hash(fake.password()),
        profile_image_url=fake.image_url(),
        uuid=uuid7,
        is_superuser=is_super_user,
    )

    db.add(_user)
    db.commit()
    db.refresh(_user)

    return _user


def create_patient(db: Session) -> models.Patient:
    """Create a test patient in the database."""
    _patient = models.Patient(
        patient_id=fake.random_int(min=10000, max=99999),
        personal_data={
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "date_of_birth": "1985-06-20",
            "gender_code": fake.random_element(elements=("M", "F", "D")),
            "nationality": "German",
        },
        contact_data={
            "address_street": fake.street_address(),
            "address_zip_code": fake.postcode(),
            "address_city": fake.city(),
        },
        billing_and_insurance={
            "insurance_type": "GKV",
            "insurance_provider": "Techniker Krankenkasse (TK)",
            "insurance_number": f"T{fake.random_int(min=1000000000, max=9999999999)}",
        },
        clinical_context={
            "internal_patient_id": f"MRN-{fake.bothify(text='??####', letters='ABCDEF')}",
            "allergies": "Penicillin, Latex",
            "blood_group": fake.random_element(elements=("A+", "A-", "B+", "B-", "AB+", "AB-", "0+", "0-")),
            "comorbidities_flag": fake.boolean(),
            "current_medication_flag": fake.boolean(),
        },
        administrative={
            "data_protection_consent": True,
            "created_at": fake.iso8601(),
        },
    )

    db.add(_patient)
    db.commit()
    db.refresh(_patient)

    return _patient
