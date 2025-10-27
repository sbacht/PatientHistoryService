from src.app.models.patient import Patient


from src.app.schemas.patient import PatientDelete


from typing import Any


from fastcrud import FastCRUD

from app.models.patient import Patient
from app.schemas.patient import PatientCreateInternal, PatientUpdate, PatientUpdateInternal, PatientDelete

CRUDPatient = FastCRUD[Patient, PatientCreateInternal, PatientUpdate, PatientUpdateInternal, PatientDelete]
crud_patients = CRUDPatient[Patient, PatientCreateInternal, PatientUpdate, PatientUpdateInternal, PatientDelete, Any](Patient)

