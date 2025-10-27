from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastcrud.paginated import PaginatedListResponse, paginated_response, compute_offset
from sqlalchemy.ext.asyncio import AsyncSession

from ...api.dependencies import get_current_user
from ...core.db.database import async_get_db
from ...core.exceptions.http_exceptions import (
    DuplicateValueException,
    NotFoundException,
)
from ...crud.crud_patients import crud_patients
from ...crud.crud_interactions import crud_interactions
from ...schemas.patient import PatientCreate, PatientRead
from ...schemas.interaction import InteractionCreate, InteractionRead, InteractionCreateInternal
from ...schemas.user import UserRead

router = APIRouter(tags=["patients"])


@router.post("/patients", response_model=PatientRead, status_code=201)
async def create_patient(
    request: Request,
    patient: PatientCreate,
    current_user: Annotated[UserRead, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Create a new patient.
    
    Requires authentication.
    """
    # Check if patient_id already exists
    patient_exists = await crud_patients.exists(db=db, patient_id=patient.patient_id)
    if patient_exists:
        raise DuplicateValueException(f"Patient with patient_id {patient.patient_id} already exists")
    
    # Convert nested Pydantic models to dicts for JSONB storage
    patient_data = patient.model_dump()
    
    # Create the patient
    db_patient = await crud_patients.create(db=db, object=patient_data)
    
    return db_patient


@router.get("/patients", response_model=PaginatedListResponse[PatientRead])
async def get_all_patients(
    request: Request,
    current_user: Annotated[UserRead, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: int = 1,
    items_per_page: int = 10,
):
    """
    Get all patients with pagination.
    
    Requires authentication.
    
    - **page**: Page number (default: 1)
    - **items_per_page**: Number of items per page (default: 10)
    """
    patients_data = await crud_patients.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        schema_to_select=PatientRead,
        is_deleted=False,
    )
    
    return paginated_response(crud_data=patients_data, page=page, items_per_page=items_per_page)


@router.get("/patients/{patient_id}", response_model=PatientRead)
async def get_patient_by_id(
    request: Request,
    patient_id: int,
    current_user: Annotated[UserRead, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Get a patient by their patient_id.
    
    Requires authentication.
    
    - **patient_id**: The unique patient identifier
    """
    db_patient = await crud_patients.get(
        db=db,
        schema_to_select=PatientRead,
        patient_id=patient_id,
        is_deleted=False,
    )
    
    if db_patient is None:
        raise NotFoundException(f"Patient with patient_id {patient_id} not found")
    
    return db_patient


@router.get("/patients/{patient_id}/interactions", response_model=PaginatedListResponse[InteractionRead])
async def get_patient_interactions(
    request: Request,
    patient_id: int,
    current_user: Annotated[UserRead, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: int = 1,
    items_per_page: int = 10,
):
    """
    Get all interactions for a specific patient.
    
    Requires authentication.
    
    - **patient_id**: The unique patient identifier
    - **page**: Page number (default: 1)
    - **items_per_page**: Number of items per page (default: 10)
    """
    # Verify patient exists
    db_patient = await crud_patients.get(
        db=db,
        schema_to_select=PatientRead,
        patient_id=patient_id,
        is_deleted=False,
    )
    
    if db_patient is None:
        raise NotFoundException(f"Patient with patient_id {patient_id} not found")
    
    # Get interactions for this patient
    interactions_data = await crud_interactions.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        schema_to_select=InteractionRead,
        patient_id=patient_id,
        is_deleted=False,
    )
    
    return paginated_response(crud_data=interactions_data, page=page, items_per_page=items_per_page)


@router.post("/patients/{patient_id}/interactions", response_model=InteractionRead, status_code=201)
async def create_patient_interaction(
    request: Request,
    patient_id: int,
    interaction: InteractionCreate,
    current_user: Annotated[UserRead, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Create a new interaction for a specific patient.
    
    Requires authentication.
    
    - **patient_id**: The unique patient identifier
    """
    # Verify patient exists
    db_patient = await crud_patients.get(
        db=db,
        schema_to_select=PatientRead,
        patient_id=patient_id,
        is_deleted=False,
    )
    
    if db_patient is None:
        raise NotFoundException(f"Patient with patient_id {patient_id} not found")
    
    # Check if interaction_id already exists
    interaction_exists = await crud_interactions.exists(db=db, interaction_id=interaction.interaction_id)
    if interaction_exists:
        raise DuplicateValueException(f"Interaction with interaction_id {interaction.interaction_id} already exists")
    
    # Create interaction with patient_id from URL
    interaction_internal = InteractionCreateInternal(
        **interaction.model_dump(),
        patient_id=patient_id
    )
    
    db_interaction = await crud_interactions.create(db=db, object=interaction_internal)
    
    return db_interaction

