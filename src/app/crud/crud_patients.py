from fastcrud import FastCRUD

from ..models.patient import Patient
from ..schemas.patient import PatientCreateInternal, PatientUpdate, PatientUpdateInternal, PatientDelete, PatientRead

CRUDPatient = FastCRUD[Patient, PatientCreateInternal, PatientUpdate, PatientUpdateInternal, PatientDelete, PatientRead]
crud_patients = CRUDPatient(Patient)
