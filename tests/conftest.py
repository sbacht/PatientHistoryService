from collections.abc import Callable, Generator
from typing import Any
from unittest.mock import AsyncMock, Mock

import pytest
from faker import Faker
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.session import Session

from src.app.core.config import settings
from src.app.main import app

DATABASE_URI = settings.POSTGRES_URI
DATABASE_PREFIX = settings.POSTGRES_SYNC_PREFIX

sync_engine = create_engine(DATABASE_PREFIX + DATABASE_URI)
local_session = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)


fake = Faker()


@pytest.fixture(scope="session")
def client() -> Generator[TestClient, Any, None]:
    with TestClient(app) as _client:
        yield _client
    app.dependency_overrides = {}
    sync_engine.dispose()


@pytest.fixture
def db() -> Generator[Session, Any, None]:
    session = local_session()
    yield session
    session.close()


def override_dependency(dependency: Callable[..., Any], mocked_response: Any) -> None:
    app.dependency_overrides[dependency] = lambda: mocked_response


@pytest.fixture
def mock_db():
    """Mock database session for unit tests."""
    return Mock(spec=AsyncSession)


@pytest.fixture
def mock_redis():
    """Mock Redis connection for unit tests."""
    mock_redis = Mock()
    mock_redis.get = AsyncMock(return_value=None)
    mock_redis.set = AsyncMock(return_value=True)
    mock_redis.delete = AsyncMock(return_value=True)
    return mock_redis


@pytest.fixture
def sample_user_data():
    """Generate sample user data for tests."""
    return {
        "name": fake.name(),
        "username": fake.user_name(),
        "email": fake.email(),
        "password": fake.password(),
    }


@pytest.fixture
def sample_user_read():
    """Generate a sample UserRead object."""
    from uuid6 import uuid7

    from src.app.schemas.user import UserRead

    return UserRead(
        id=1,
        uuid=uuid7(),
        name=fake.name(),
        username=fake.user_name(),
        email=fake.email(),
        profile_image_url=fake.image_url(),
        is_superuser=False,
        created_at=fake.date_time(),
        updated_at=fake.date_time(),
        tier_id=None,
    )


@pytest.fixture
def current_user_dict():
    """Mock current user from auth dependency."""
    return {
        "id": 1,
        "username": fake.user_name(),
        "email": fake.email(),
        "name": fake.name(),
        "is_superuser": False,
    }


@pytest.fixture
def sample_patient_data():
    """Generate sample patient data for tests."""
    return {
        "patient_id": fake.random_int(min=10000, max=99999),
        "personal_data": {
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "date_of_birth": "1985-06-20",
            "gender_code": fake.random_element(elements=("M", "F", "D")),
            "nationality": "German",
        },
        "contact_data": {
            "address_street": fake.street_address(),
            "address_zip_code": fake.postcode(),
            "address_city": fake.city(),
        },
        "billing_and_insurance": {
            "insurance_type": "GKV",
            "insurance_provider": "Techniker Krankenkasse (TK)",
            "insurance_number": f"T{fake.random_int(min=1000000000, max=9999999999)}",
        },
        "clinical_context": {
            "internal_patient_id": f"MRN-{fake.bothify(text='??####', letters='ABCDEF')}",
            "allergies": "Penicillin, Latex",
            "blood_group": fake.random_element(elements=("A+", "A-", "B+", "B-", "AB+", "AB-", "0+", "0-")),
            "comorbidities_flag": fake.boolean(),
            "current_medication_flag": fake.boolean(),
        },
        "administrative": {
            "data_protection_consent": True,
            "created_at": fake.iso8601(),
        },
    }


@pytest.fixture
def sample_patient_read(sample_patient_data):
    """Generate a sample PatientRead object."""
    from src.app.schemas.patient import PatientRead

    return PatientRead(
        id=1,
        **sample_patient_data,
        created_at=fake.date_time(),
        updated_at=None,
    )


@pytest.fixture
def sample_interaction_data():
    """Generate sample interaction data for tests."""
    return {
        "interaction_id": fake.random_int(min=100, max=9999),
        "type_id": fake.random_int(min=1, max=7),
        "interaction_date": fake.iso8601(),
        "notes": "Patient presented with flu-like symptoms. Treatment recommended.",
        "status_id": fake.random_int(min=1, max=5),
        "ebm_gop_code": "03220",
        "created_by_user_id": fake.random_int(min=1, max=100),
        "last_modified_at": fake.iso8601(),
    }


@pytest.fixture
def sample_interaction_read(sample_interaction_data):
    """Generate a sample InteractionRead object."""
    from src.app.schemas.interaction import InteractionRead

    return InteractionRead(
        id=1,
        patient_id=12345,
        **sample_interaction_data,
        created_at=fake.date_time(),
        updated_at=None,
    )
