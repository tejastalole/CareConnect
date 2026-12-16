from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from app.models.appointment import AppointmentStatus

class AppointmentCreate(BaseModel):
    doctor_id: int
    scheduled_at: datetime
    reason: str = Field(min_length=3, max_length=500)

class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus
    notes: str | None = None

class AppointmentOut(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    scheduled_at: datetime
    reason: str
    status: AppointmentStatus
    notes: str | None
    model_config = ConfigDict(from_attributes=True)
