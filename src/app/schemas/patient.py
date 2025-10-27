from datetime import datetime
from typing import Annotated, Optional

from pydantic import BaseModel, Field, ConfigDict


# Nested schemas
class PersonalData(BaseModel):
    first_name: Annotated[str, Field(min_length=1, max_length=100, examples=["Maximilian"])]
    last_name: Annotated[str, Field(min_length=1, max_length=100, examples=["Mustermann"])]
    date_of_birth: Annotated[str, Field(examples=["1985-06-20"])]  # Consider using date type
    gender_code: Annotated[str, Field(min_length=1, max_length=10, examples=["M"])]
    nationality: Annotated[str, Field(max_length=100, examples=["German"])]


class ContactData(BaseModel):
    address_street: Annotated[str, Field(max_length=200, examples=["Musterweg 14"])]
    address_zip_code: Annotated[str, Field(max_length=10, examples=["80331"])]
    address_city: Annotated[str, Field(max_length=100, examples=["München"])]


class BillingAndInsurance(BaseModel):
    insurance_type: Annotated[str, Field(max_length=50, examples=["GKV"])]
    insurance_provider: Annotated[str, Field(max_length=200, examples=["Techniker Krankenkasse (TK)"])]
    insurance_number: Annotated[str, Field(max_length=50, examples=["T1234567890"])]


class ClinicalContext(BaseModel):
    internal_patient_id: Annotated[str, Field(max_length=50, examples=["MRN-1A2B3C"])]
    allergies: Annotated[str, Field(examples=["Penicillin, Latex"])]
    blood_group: Annotated[str, Field(max_length=10, examples=["A+"])]
    comorbidities_flag: Annotated[bool, Field(examples=[True])]
    current_medication_flag: Annotated[bool, Field(examples=[True])]


class Administrative(BaseModel):
    data_protection_consent: Annotated[bool, Field(examples=[True])]
    created_at: Annotated[datetime, Field(examples=["2025-10-27T14:25:06Z"])]


# Main Patient schemas
class PatientBase(BaseModel):
    patient_id: Annotated[int, Field(gt=0, examples=[12345])]
    personal_data: PersonalData
    contact_data: ContactData
    billing_and_insurance: BillingAndInsurance
    clinical_context: ClinicalContext
    administrative: Administrative


class Patient(PatientBase):
    pass


class PatientRead(PatientBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class PatientCreate(PatientBase):
    pass


class PatientCreateInternal(PatientCreate):
    pass


class PatientUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    patient_id: Optional[int] = None
    personal_data: Optional[PersonalData] = None
    contact_data: Optional[ContactData] = None
    billing_and_insurance: Optional[BillingAndInsurance] = None
    clinical_context: Optional[ClinicalContext] = None
    administrative: Optional[Administrative] = None


class PatientUpdateInternal(BaseModel):
    updated_at: datetime


class PatientDelete(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    is_deleted: bool
    deleted_at: datetime

