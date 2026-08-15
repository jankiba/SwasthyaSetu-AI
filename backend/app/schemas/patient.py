from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PatientBase(BaseModel):
    name: str
    age: int
    sex: str
    village: Optional[str] = None
    district: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: str = "en"
    blood_group: Optional[str] = None
    known_conditions: Optional[str] = None
    assigned_asha_worker_id: Optional[int] = None
    phc_id: Optional[int] = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = None
    sex: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: Optional[str] = None
    blood_group: Optional[str] = None
    known_conditions: Optional[str] = None
    assigned_asha_worker_id: Optional[int] = None
    phc_id: Optional[int] = None


class PatientOut(PatientBase):
    id: int
    user_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
