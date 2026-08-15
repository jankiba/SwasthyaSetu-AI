import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.database.connection import Base


class FollowUpPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class FollowUpStatus(str, enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    MISSED = "MISSED"
    RESCHEDULED = "RESCHEDULED"


class FollowUp(Base):
    __tablename__ = "followups"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    triage_session_id = Column(Integer, ForeignKey("triage_sessions.id"), nullable=True)
    assigned_asha_id = Column(Integer, ForeignKey("asha_workers.id"), nullable=False)
    reason = Column(String)
    scheduled_date = Column(String, nullable=False)   # YYYY-MM-DD
    priority = Column(SAEnum(FollowUpPriority), default=FollowUpPriority.MEDIUM)
    status = Column(SAEnum(FollowUpStatus), default=FollowUpStatus.PENDING)
    notes = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="followups")
    triage_session = relationship("TriageSession", back_populates="followups")
    assigned_asha = relationship("ASHAWorker", back_populates="followups")
