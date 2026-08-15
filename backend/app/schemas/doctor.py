from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class DoctorAvailabilityOut(BaseModel):
    id: int
    doctor_id: int
    day_of_week: int
    start_time: str
    end_time: str
    slot_duration_minutes: int
    max_slots: int

    class Config:
        from_attributes = True


class DoctorOut(BaseModel):
    id: int
    name: str
    specialization: str
    phone: Optional[str] = None
    email: Optional[str] = None
    years_experience: int
    languages: Optional[List[str]] = []
    is_available: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TimeSlot(BaseModel):
    time: str
    available: bool
