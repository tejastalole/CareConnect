from pydantic import BaseModel, Field, ConfigDict

class MedicalRecordCreate(BaseModel):
    patient_id: int
    appointment_id: int | None = None
    diagnosis: str = Field(min_length=2, max_length=500)
    prescription: str | None = None
    clinical_notes: str | None = None

class MedicalRecordOut(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    appointment_id: int | None
    diagnosis: str
    prescription: str | None
    clinical_notes: str | None
    model_config = ConfigDict(from_attributes=True)
