## Patient Management API

This application includes a comprehensive **Patient Management System** with full CRUD operations and interaction tracking.

### Overview

The Patient Management API provides:

- **Patient Records Management** - Store complete patient information including personal, contact, billing, and clinical data
- **Patient Interactions** - Track medical interactions (consultations, lab work, phone calls, etc.)
- **German Healthcare Integration** - Support for German health insurance types, EBM/GOP billing codes, and ICD-10 classifications

### Patient Entity

**Structure:**
```json
{
  "patient_id": 12345,
  "personal_data": {
    "first_name": "Maximilian",
    "last_name": "Mustermann",
    "date_of_birth": "1985-06-20",
    "gender_code": "M",
    "nationality": "German"
  },
  "contact_data": {
    "address_street": "Musterweg 14",
    "address_zip_code": "80331",
    "address_city": "München"
  },
  "billing_and_insurance": {
    "insurance_type": "GKV",
    "insurance_provider": "Techniker Krankenkasse (TK)",
    "insurance_number": "T1234567890"
  },
  "clinical_context": {
    "internal_patient_id": "MRN-1A2B3C",
    "allergies": "Penicillin, Latex",
    "blood_group": "A+",
    "comorbidities_flag": true,
    "current_medication_flag": true
  },
  "administrative": {
    "data_protection_consent": true,
    "created_at": "2025-10-27T14:25:06Z"
  }
}
```

### Patient API Endpoints

#### Create Patient
**POST** `/api/v1/patients`

Create a new patient record.

```bash
curl -X POST "http://localhost:8000/api/v1/patients" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 12345,
    "personal_data": {...},
    "contact_data": {...},
    ...
  }'
```

#### Get All Patients
**GET** `/api/v1/patients?page=1&items_per_page=10`

Retrieve paginated list of all patients.

```bash
curl -X GET "http://localhost:8000/api/v1/patients" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Get Patient by ID
**GET** `/api/v1/patients/{patient_id}`

Retrieve a specific patient by their patient_id.

```bash
curl -X GET "http://localhost:8000/api/v1/patients/12345" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Patient Interactions

Interactions track all medical contacts with a patient (consultations, lab work, phone calls, etc.).

#### Interaction Types

The system supports 7 predefined interaction types:

1. **Sprechstunde** - Standard consultation/office visit
2. **Hausbesuch** - Home visit for immobile/acutely ill patients
3. **Laborleistung** - Laboratory service/procedure
4. **Befundbesprechung** - Discussion of lab results or imaging findings
5. **Telefonkonsultation** - Telephone consultation
6. **Akutbehandlung** - Immediate care for acute illness/injury
7. **Verordnung** - Prescription or medical order issuance

#### Get Patient Interactions
**GET** `/api/v1/patients/{patient_id}/interactions?page=1&items_per_page=10`

Retrieve all interactions for a specific patient.

```bash
curl -X GET "http://localhost:8000/api/v1/patients/12345/interactions" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Create Patient Interaction
**POST** `/api/v1/patients/{patient_id}/interactions`

Create a new interaction for a patient.

```bash
curl -X POST "http://localhost:8000/api/v1/patients/12345/interactions" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "interaction_id": 987,
    "type_id": 1,
    "interaction_date": "2025-10-27T14:45:00Z",
    "notes": "Patient presented with flu-like symptoms...",
    "status_id": 3,
    "ebm_gop_code": "03220",
    "created_by_user_id": 42,
    "last_modified_at": "2025-10-27T14:50:27Z"
  }'
```

### Patient API Tests

Comprehensive test coverage for all patient endpoints:

```bash
# Run all patient tests
uv run pytest tests/test_patient.py -v

# Run specific test class
uv run pytest tests/test_patient.py::TestCreatePatient -v

# Run with coverage
uv run pytest tests/test_patient.py --cov=src/app/api/v1/patients --cov-report=html
```

**Test Coverage:**
- ✅ Patient creation (success, duplicate validation)
- ✅ Patient retrieval (single, paginated, not found)
- ✅ Interaction creation (success, patient validation, duplicate validation)
- ✅ Interaction retrieval (paginated, patient validation)

## Demo Data Setup

To quickly populate your database with realistic demo data, use the demo data script.

### Prerequisites

1. **Create database tables** (if not already done):
```bash
cd src
uv run alembic upgrade head
```

2. **Create interaction types** (required for foreign key constraints):
```bash
uv run python -m src.scripts.create_interaction_types
```

### Creating Demo Data

The demo data script creates:
- **3 Patient Records** with complete German healthcare information
- **15 Interactions** (5 per patient) with realistic medical notes

#### Option 1: Terminal

```bash
uv run python -m src.scripts.create_demo_data
```

#### Option 2: VS Code Debugger

1. Open Debug panel (Ctrl+Shift+D)
2. Select "Create Demo Data" from dropdown
3. Press F5 or click "Run"

#### Option 3: Docker

```bash
docker-compose up -d
docker-compose exec web python -m src.scripts.create_demo_data
```

### Demo Data Details

**Demo Patients:**

1. **Maximilian Mustermann** (ID: 10001)
   - Location: München, Bavaria
   - Insurance: GKV/Techniker Krankenkasse
   - Blood Group: A+
   - Conditions: Hypertension, taking medication

2. **Anna Schmidt** (ID: 10002)
   - Location: Berlin
   - Insurance: GKV/AOK Bayern
   - Blood Group: O-
   - Conditions: Aspirin allergy, on medication

3. **Hans Wagner** (ID: 10003)
   - Location: Stuttgart, Baden-Württemberg
   - Insurance: PKV/Allianz
   - Blood Group: B+
   - Conditions: Multiple comorbidities, on medication

**Sample Interaction Workflow:**

Each patient has interactions following a realistic healthcare workflow:

1. Initial consultation (Sprechstunde)
2. Lab work ordered (Laborleistung)
3. Results discussion (Befundbesprechung)
4. Phone follow-up (Telefonkonsultation)
5. Follow-up visit (Sprechstunde)

### Verifying Demo Data

After creating demo data, verify it in the API:

```bash
# Get all patients
curl http://localhost:8000/api/v1/patients -H "Authorization: Bearer YOUR_TOKEN"

# Get specific patient
curl http://localhost:8000/api/v1/patients/10001 -H "Authorization: Bearer YOUR_TOKEN"

# Get patient interactions
curl http://localhost:8000/api/v1/patients/10001/interactions -H "Authorization: Bearer YOUR_TOKEN"
```

Or access the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc



## References

This project was inspired by a few projects, it's based on them with things changed to the way I like (and pydantic, sqlalchemy updated)

- [`Full Stack FastAPI and PostgreSQL`](https://github.com/tiangolo/full-stack-fastapi-postgresql) by @tiangolo himself
- [`FastAPI Microservices`](https://github.com/Kludex/fastapi-microservices) by @kludex which heavily inspired this boilerplate
- [`Async Web API with FastAPI + SQLAlchemy 2.0`](https://github.com/rhoboro/async-fastapi-sqlalchemy) for sqlalchemy 2.0 ORM examples
- [`FastaAPI Rocket Boilerplate`](https://github.com/asacristani/fastapi-rocket-boilerplate/tree/main) for docker compose
