import asyncio
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import insert, select

from ..app.core.db.database import AsyncSession, async_engine, local_session
from ..app.models.interaction import Interaction
from ..app.models.patient import Patient
from ..app.models.interaction_type import InteractionType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def parse_iso_datetime(date_string: str) -> datetime:
    """Parse ISO 8601 datetime string to datetime object."""
    # Remove 'Z' and parse
    if date_string.endswith('Z'):
        date_string = date_string[:-1] + '+00:00'
    return datetime.fromisoformat(date_string)


# Demo patients data
DEMO_PATIENTS = [
    {
        "patient_id": 10001,
        "personal_data": {
            "first_name": "Maximilian",
            "last_name": "Mustermann",
            "date_of_birth": "1985-06-20",
            "gender_code": "M",
            "nationality": "German",
        },
        "contact_data": {
            "address_street": "Musterweg 14",
            "address_zip_code": "80331",
            "address_city": "München",
        },
        "billing_and_insurance": {
            "insurance_type": "GKV",
            "insurance_provider": "Techniker Krankenkasse (TK)",
            "insurance_number": "T123456789",
        },
        "clinical_context": {
            "internal_patient_id": "MRN-1A2B3C",
            "allergies": "Penicillin, Latex",
            "blood_group": "A+",
            "comorbidities_flag": True,
            "current_medication_flag": True,
        },
        "administrative": {
            "data_protection_consent": True,
            "created_at": "2025-01-15T10:30:00Z",
        },
    },
    {
        "patient_id": 10002,
        "personal_data": {
            "first_name": "Anna",
            "last_name": "Schmidt",
            "date_of_birth": "1992-03-15",
            "gender_code": "F",
            "nationality": "German",
        },
        "contact_data": {
            "address_street": "Hauptstraße 42",
            "address_zip_code": "10115",
            "address_city": "Berlin",
        },
        "billing_and_insurance": {
            "insurance_type": "GKV",
            "insurance_provider": "AOK Bayern",
            "insurance_number": "A987654321",
        },
        "clinical_context": {
            "internal_patient_id": "MRN-4D5E6F",
            "allergies": "Aspirin",
            "blood_group": "O-",
            "comorbidities_flag": False,
            "current_medication_flag": True,
        },
        "administrative": {
            "data_protection_consent": True,
            "created_at": "2025-01-20T14:15:00Z",
        },
    },
    {
        "patient_id": 10003,
        "personal_data": {
            "first_name": "Hans",
            "last_name": "Wagner",
            "date_of_birth": "1965-11-08",
            "gender_code": "M",
            "nationality": "German",
        },
        "contact_data": {
            "address_street": "Schillerstraße 7",
            "address_zip_code": "70173",
            "address_city": "Stuttgart",
        },
        "billing_and_insurance": {
            "insurance_type": "PKV",
            "insurance_provider": "Allianz Private Krankenversicherung",
            "insurance_number": "P111222333",
        },
        "clinical_context": {
            "internal_patient_id": "MRN-7G8H9I",
            "allergies": "Iodine",
            "blood_group": "B+",
            "comorbidities_flag": True,
            "current_medication_flag": True,
        },
        "administrative": {
            "data_protection_consent": True,
            "created_at": "2025-01-10T09:45:00Z",
        },
    },
]

# Demo interactions for each patient
DEMO_INTERACTIONS = [
    {
        "interaction_id": 50001,
        "type_id": 1,  # Sprechstunde
        "interaction_date": "2025-10-27T08:00:00Z",
        "notes": "Initial consultation. Blood pressure elevated. Recommend lifestyle changes.",
        "status_id": 3,
        "ebm_gop_code": "03040",
        "created_by_user_id": 1,
        "last_modified_at": "2025-10-27T08:30:00Z",
    },
    {
        "interaction_id": 50002,
        "type_id": 3,  # Laborleistung
        "interaction_date": "2025-10-28T09:15:00Z",
        "notes": "Blood work ordered. Fasting sample collected.",
        "status_id": 3,
        "ebm_gop_code": "32025",
        "created_by_user_id": 1,
        "last_modified_at": "2025-10-28T09:45:00Z",
    },
    {
        "interaction_id": 50003,
        "type_id": 4,  # Befundbesprechung
        "interaction_date": "2025-10-30T10:30:00Z",
        "notes": "Lab results reviewed. Cholesterol levels slightly elevated. Start statin therapy.",
        "status_id": 3,
        "ebm_gop_code": "03071",
        "created_by_user_id": 1,
        "last_modified_at": "2025-10-30T11:00:00Z",
    },
    {
        "interaction_id": 50004,
        "type_id": 5,  # Telefonkonsultation
        "interaction_date": "2025-11-02T14:00:00Z",
        "notes": "Follow-up call regarding medication adjustment. Patient reports good tolerance.",
        "status_id": 3,
        "ebm_gop_code": "03040",
        "created_by_user_id": 1,
        "last_modified_at": "2025-11-02T14:20:00Z",
    },
    {
        "interaction_id": 50005,
        "type_id": 1,  # Sprechstunde
        "interaction_date": "2025-11-05T15:30:00Z",
        "notes": "Follow-up visit. Blood pressure normalized. Continue current medication.",
        "status_id": 3,
        "ebm_gop_code": "03040",
        "created_by_user_id": 1,
        "last_modified_at": "2025-11-05T16:00:00Z",
    },
]
# Predefined interaction types
INTERACTION_TYPES = [
    {
        "type_name": "Sprechstunde",
        "description": "Standard consultation/office visit with the patient."
    },
    {
        "type_name": "Hausbesuch",
        "description": "Home visit, typically for immobile or acutely ill patients."
    },
    {
        "type_name": "Laborleistung",
        "description": "Laboratory service/procedure performed (e.g., blood draw, swab)."
    },
    {
        "type_name": "Befundbesprechung",
        "description": "Discussion of lab results or imaging findings."
    },
    {
        "type_name": "Telefonkonsultation",
        "description": "Consultation conducted via telephone (billable under EBM/GOÄ)."
    },
    {
        "type_name": "Akutbehandlung",
        "description": "Immediate care for an acute illness or injury."
    },
    {
        "type_name": "Verordnung",
        "description": "Prescription or medical order issuance without a full consultation."
    }
]

async def create_interaction_types(session: AsyncSession) -> None:
    """Create all predefined interaction types if they don't exist."""
    try:
        for interaction_type_data in INTERACTION_TYPES:
            # Check if type already exists
            query = select(InteractionType).filter_by(type_name=interaction_type_data["type_name"])
            result = await session.execute(query)
            existing_type = result.scalar_one_or_none()
            
            if existing_type is None:
                # Insert new interaction type
                async with async_engine.connect() as conn:
                    stmt = insert(InteractionType).values(interaction_type_data)
                    await conn.execute(stmt)
                    await conn.commit()
                    logger.info(f"Created interaction type: {interaction_type_data['type_name']}")
            else:
                logger.info(f"Interaction type already exists: {interaction_type_data['type_name']}")
        
        logger.info("All interaction types processed successfully.")
    
    except Exception as e:
        logger.error(f"Error creating interaction types: {e}")
        raise


async def create_demo_patients(session: AsyncSession) -> list[int]:
    """Create demo patients and return their patient_ids."""
    patient_ids = []
    
    try:
        for patient_data in DEMO_PATIENTS:
            # Check if patient already exists
            from sqlalchemy import select
            query = select(Patient).filter_by(patient_id=patient_data["patient_id"])
            result = await session.execute(query)
            existing_patient = result.scalar_one_or_none()
            
            if existing_patient is None:
                now = datetime.now(UTC)
                patient_to_insert = {
                    **patient_data,
                    "created_at": now,
                    "updated_at": now,
                    "is_deleted": False,
                }
                
                async with async_engine.connect() as conn:
                    stmt = insert(Patient).values(patient_to_insert)
                    await conn.execute(stmt)
                    await conn.commit()
                    logger.info(f"Created patient: {patient_data['patient_id']} - {patient_data['personal_data']['first_name']} {patient_data['personal_data']['last_name']}")
                
                patient_ids.append(patient_data["patient_id"])
            else:
                logger.info(f"Patient already exists: {patient_data['patient_id']}")
                patient_ids.append(patient_data["patient_id"])
        
        return patient_ids
    
    except Exception as e:
        logger.error(f"Error creating demo patients: {e}")
        raise


async def create_demo_interactions(session: AsyncSession, patient_ids: list[int]) -> None:
    """Create demo interactions for each patient."""
    try:
        base_interaction_id = 50001
        
        for idx, patient_id in enumerate(patient_ids):
            logger.info(f"\nCreating interactions for patient {patient_id}...")
            
            for inter_idx, interaction_data in enumerate(DEMO_INTERACTIONS):
                # Generate unique interaction_id for each patient
                unique_interaction_id = base_interaction_id + (idx * 100) + inter_idx
                
                # Check if interaction already exists
                from sqlalchemy import select
                query = select(Interaction).filter_by(interaction_id=unique_interaction_id)
                result = await session.execute(query)
                existing_interaction = result.scalar_one_or_none()
                
                if existing_interaction is None:
                    now = datetime.now(UTC)
                    interaction_to_insert = {
                        **interaction_data,
                        "interaction_id": unique_interaction_id,
                        "patient_id": patient_id,
                        "interaction_date": parse_iso_datetime(interaction_data["interaction_date"]),
                        "last_modified_at": parse_iso_datetime(interaction_data["last_modified_at"]),
                        "created_at": now,
                        "updated_at": now,
                        "is_deleted": False,
                    }
                    
                    async with async_engine.connect() as conn:
                        stmt = insert(Interaction).values(interaction_to_insert)
                        await conn.execute(stmt)
                        await conn.commit()
                        logger.info(f"  Created interaction {unique_interaction_id} (Type: {interaction_data['type_id']})")
                else:
                    logger.info(f"  Interaction already exists: {unique_interaction_id}")
    
    except Exception as e:
        logger.error(f"Error creating demo interactions: {e}")
        raise


async def main():
    """Main entry point for demo data creation."""
    logger.info("=" * 60)
    logger.info("Starting Demo Data Creation")
    logger.info("=" * 60)
    
    async with local_session() as session:
        try:
            # Create interaction types
            await create_interaction_types(session)

            # Create patients
            logger.info("\n📋 Creating demo patients...")
            patient_ids = await create_demo_patients(session)
            
            # Create interactions
            logger.info("\n📝 Creating demo interactions...")
            await create_demo_interactions(session, patient_ids)
            
            logger.info("\n" + "=" * 60)
            logger.info("Demo data creation completed successfully!")
            logger.info(f"   - Created {len(patient_ids)} patients")
            logger.info(f"   - Created {len(patient_ids) * len(DEMO_INTERACTIONS)} interactions")
            logger.info("=" * 60)
        
        except Exception as e:
            logger.error(f"Demo data creation failed: {e}")
            raise


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
