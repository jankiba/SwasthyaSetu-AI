from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.followup import FollowUpPriority, FollowUpStatus


class FollowUpCreate(BaseModel):
    patient_id: int
    triage_session_id: Optional[int] = None
    assigned_asha_id: int
    reason: Optional[str] = None
    scheduled_date: str    # YYYY-MM-DD
    priority: FollowUpPriority = FollowUpPriority.MEDIUM
    notes: Optional[str] = None


class FollowUpUpdate(BaseModel):
    status: Optional[FollowUpStatus] = None
    scheduled_date: Optional[str] = None
    notes: Optional[str] = None
    priority: Optional[FollowUpPriority] = None


class FollowUpOut(BaseModel):
    id: int
    patient_id: int
    triage_session_id: Optional[int] = None
    assigned_asha_id: int
    reason: Optional[str] = None
    scheduled_date: str
    priority: FollowUpPriority
    status: FollowUpStatus
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
