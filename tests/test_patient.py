"""Unit tests for patient API endpoints."""

from unittest.mock import AsyncMock, Mock, patch

import pytest

from src.app.api.v1.patients import (
    create_patient,
    create_patient_interaction,
    get_all_patients,
    get_patient_by_id,
    get_patient_interactions,
)
from src.app.core.exceptions.http_exceptions import DuplicateValueException, NotFoundException
from src.app.schemas.patient import PatientCreate


class TestCreatePatient:
    """Test patient creation endpoint."""

    @pytest.mark.asyncio
    async def test_create_patient_success(self, mock_db, sample_patient_data, sample_patient_read, current_user_dict):
        """Test successful patient creation."""
        patient_create = PatientCreate(**sample_patient_data)

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud:
            # Mock that patient_id doesn't exist
            mock_crud.exists = AsyncMock(return_value=False)
            mock_crud.create = AsyncMock(return_value=sample_patient_read)

            result = await create_patient(Mock(), patient_create, current_user_dict, mock_db)

            assert result == sample_patient_read
            mock_crud.exists.assert_called_once_with(db=mock_db, patient_id=patient_create.patient_id)
            mock_crud.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_patient_duplicate_id(self, mock_db, sample_patient_data, current_user_dict):
        """Test patient creation with duplicate patient_id."""
        patient_create = PatientCreate(**sample_patient_data)

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud:
            # Mock that patient_id already exists
            mock_crud.exists = AsyncMock(return_value=True)

            with pytest.raises(DuplicateValueException, match="Patient with patient_id .* already exists"):
                await create_patient(Mock(), patient_create, current_user_dict, mock_db)

            mock_crud.exists.assert_called_once_with(db=mock_db, patient_id=patient_create.patient_id)


class TestGetAllPatients:
    """Test patients list endpoint."""

    @pytest.mark.asyncio
    async def test_get_all_patients_success(self, mock_db, current_user_dict):
        """Test successful patients list retrieval."""
        mock_patients_data = {"data": [{"id": 1, "patient_id": 12345}, {"id": 2, "patient_id": 67890}], "total_count": 2}

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud:
            mock_crud.get_multi = AsyncMock(return_value=mock_patients_data)

            with patch("src.app.api.v1.patients.paginated_response") as mock_paginated:
                expected_response = {
                    "data": [{"id": 1, "patient_id": 12345}, {"id": 2, "patient_id": 67890}],
                    "pagination": {},
                }
                mock_paginated.return_value = expected_response

                result = await get_all_patients(Mock(), current_user_dict, mock_db, page=1, items_per_page=10)

                assert result == expected_response
                mock_crud.get_multi.assert_called_once()
                mock_paginated.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_all_patients_pagination(self, mock_db, current_user_dict):
        """Test patients list with custom pagination."""
        mock_patients_data = {"data": [], "total_count": 0}

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud:
            mock_crud.get_multi = AsyncMock(return_value=mock_patients_data)

            with patch("src.app.api.v1.patients.paginated_response") as mock_paginated:
                with patch("src.app.api.v1.patients.compute_offset") as mock_compute:
                    mock_compute.return_value = 20
                    mock_paginated.return_value = {"data": [], "pagination": {}}

                    await get_all_patients(Mock(), current_user_dict, mock_db, page=3, items_per_page=10)

                    mock_compute.assert_called_once_with(3, 10)


class TestGetPatientById:
    """Test patient retrieval by ID endpoint."""

    @pytest.mark.asyncio
    async def test_get_patient_by_id_success(self, mock_db, sample_patient_read, current_user_dict):
        """Test successful patient retrieval by patient_id."""
        patient_id = sample_patient_read.patient_id

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud:
            mock_crud.get = AsyncMock(return_value=sample_patient_read)

            result = await get_patient_by_id(Mock(), patient_id, current_user_dict, mock_db)

            assert result == sample_patient_read
            mock_crud.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_patient_by_id_not_found(self, mock_db, current_user_dict):
        """Test patient retrieval when patient doesn't exist."""
        patient_id = 99999

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud:
            mock_crud.get = AsyncMock(return_value=None)

            with pytest.raises(NotFoundException, match="Patient with patient_id .* not found"):
                await get_patient_by_id(Mock(), patient_id, current_user_dict, mock_db)


class TestGetPatientInteractions:
    """Test patient interactions retrieval endpoint."""

    @pytest.mark.asyncio
    async def test_get_patient_interactions_success(self, mock_db, sample_patient_read, current_user_dict):
        """Test successful retrieval of patient interactions."""
        patient_id = sample_patient_read.patient_id
        mock_interactions_data = {
            "data": [
                {"id": 1, "interaction_id": 987, "patient_id": patient_id},
                {"id": 2, "interaction_id": 988, "patient_id": patient_id},
            ],
            "total_count": 2,
        }

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud_patients:
            with patch("src.app.api.v1.patients.crud_interactions") as mock_crud_interactions:
                # Mock patient exists
                mock_crud_patients.get = AsyncMock(return_value=sample_patient_read)
                # Mock interactions retrieval
                mock_crud_interactions.get_multi = AsyncMock(return_value=mock_interactions_data)

                with patch("src.app.api.v1.patients.paginated_response") as mock_paginated:
                    expected_response = {
                        "data": mock_interactions_data["data"],
                        "pagination": {},
                    }
                    mock_paginated.return_value = expected_response

                    result = await get_patient_interactions(
                        Mock(), patient_id, current_user_dict, mock_db, page=1, items_per_page=10
                    )

                    assert result == expected_response
                    mock_crud_patients.get.assert_called_once()
                    mock_crud_interactions.get_multi.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_patient_interactions_patient_not_found(self, mock_db, current_user_dict):
        """Test retrieving interactions when patient doesn't exist."""
        patient_id = 99999

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud_patients:
            mock_crud_patients.get = AsyncMock(return_value=None)

            with pytest.raises(NotFoundException, match="Patient with patient_id .* not found"):
                await get_patient_interactions(Mock(), patient_id, current_user_dict, mock_db)


class TestCreatePatientInteraction:
    """Test patient interaction creation endpoint."""

    @pytest.mark.asyncio
    async def test_create_interaction_success(
        self, mock_db, sample_patient_read, sample_interaction_data, sample_interaction_read, current_user_dict
    ):
        """Test successful interaction creation."""
        from src.app.schemas.interaction import InteractionCreate

        patient_id = sample_patient_read.patient_id
        interaction_create = InteractionCreate(**sample_interaction_data)

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud_patients:
            with patch("src.app.api.v1.patients.crud_interactions") as mock_crud_interactions:
                # Mock patient exists
                mock_crud_patients.get = AsyncMock(return_value=sample_patient_read)
                # Mock interaction_id doesn't exist
                mock_crud_interactions.exists = AsyncMock(return_value=False)
                # Mock interaction creation
                mock_crud_interactions.create = AsyncMock(return_value=sample_interaction_read)

                result = await create_patient_interaction(
                    Mock(), patient_id, interaction_create, current_user_dict, mock_db
                )

                assert result == sample_interaction_read
                mock_crud_patients.get.assert_called_once()
                mock_crud_interactions.exists.assert_called_once_with(
                    db=mock_db, interaction_id=interaction_create.interaction_id
                )
                mock_crud_interactions.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_interaction_patient_not_found(self, mock_db, sample_interaction_data, current_user_dict):
        """Test interaction creation when patient doesn't exist."""
        from src.app.schemas.interaction import InteractionCreate

        patient_id = 99999
        interaction_create = InteractionCreate(**sample_interaction_data)

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud_patients:
            mock_crud_patients.get = AsyncMock(return_value=None)

            with pytest.raises(NotFoundException, match="Patient with patient_id .* not found"):
                await create_patient_interaction(Mock(), patient_id, interaction_create, current_user_dict, mock_db)

    @pytest.mark.asyncio
    async def test_create_interaction_duplicate_id(
        self, mock_db, sample_patient_read, sample_interaction_data, current_user_dict
    ):
        """Test interaction creation with duplicate interaction_id."""
        from src.app.schemas.interaction import InteractionCreate

        patient_id = sample_patient_read.patient_id
        interaction_create = InteractionCreate(**sample_interaction_data)

        with patch("src.app.api.v1.patients.crud_patients") as mock_crud_patients:
            with patch("src.app.api.v1.patients.crud_interactions") as mock_crud_interactions:
                # Mock patient exists
                mock_crud_patients.get = AsyncMock(return_value=sample_patient_read)
                # Mock interaction_id already exists
                mock_crud_interactions.exists = AsyncMock(return_value=True)

                with pytest.raises(DuplicateValueException, match="Interaction with interaction_id .* already exists"):
                    await create_patient_interaction(
                        Mock(), patient_id, interaction_create, current_user_dict, mock_db
                    )

                mock_crud_interactions.exists.assert_called_once_with(
                    db=mock_db, interaction_id=interaction_create.interaction_id
                )

