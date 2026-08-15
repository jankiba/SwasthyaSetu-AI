from pydantic import BaseModel
from typing import List, Optional


class ASHADashboard(BaseModel):
    total_patients: int
    pending_followups: int
    overdue_followups: int
    completed_followups_this_week: int
    recent_triage_count: int
    urgent_cases: int


class PHCDashboard(BaseModel):
    total_patients: int
    total_doctors: int
    appointments_today: int
    appointments_this_week: int
    low_stock_medicines: int
    out_of_stock_medicines: int
    pending_followups: int
    triage_by_severity: dict


class PatientDashboard(BaseModel):
    patient_name: str
    total_triage_sessions: int
    upcoming_appointments: int
    pending_followups: int
    last_triage_severity: Optional[str] = None
    last_triage_date: Optional[str] = None
