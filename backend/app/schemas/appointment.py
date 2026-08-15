from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.appointment import AppointmentStatus, ConsultationType


class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    triage_session_id: Optional[int] = None
    scheduled_date: str    # YYYY-MM-DD
    scheduled_time: str    # HH:MM
    duration_minutes: int = 15
    consultation_type: ConsultationType = ConsultationType.IN_PERSON
    notes: Optional[str] = None


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus


class AppointmentOut(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    triage_session_id: Optional[int] = None
    scheduled_date: str
    scheduled_time: str
    duration_minutes: int
    status: AppointmentStatus
    consultation_type: ConsultationType
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
