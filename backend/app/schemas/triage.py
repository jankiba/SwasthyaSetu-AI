from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.triage import SeverityLevel


class TriageRequest(BaseModel):
    patient_id: Optional[int] = None
    raw_input: str
    input_language: str = "en"


class TriageOut(BaseModel):
    id: int
    patient_id: Optional[int]
    raw_input: str
    input_language: str
    extracted_symptoms: Optional[List[str]] = []
    duration_description: Optional[str] = None
    severity: SeverityLevel
    severity_score: int
    reasoning_summary: Optional[str] = None
    recommended_action: Optional[str] = None
    requires_doctor: bool
    requires_emergency: bool
    ai_explanation: Optional[str] = None
    created_at: datetime
    created_by_id: Optional[int] = None

    class Config:
        from_attributes = True
