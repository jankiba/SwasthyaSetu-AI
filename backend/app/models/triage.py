import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.database.connection import Base


class SeverityLevel(str, enum.Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    ORANGE = "ORANGE"
    RED = "RED"


class TriageSession(Base):
    __tablename__ = "triage_sessions"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=True)
    raw_input = Column(Text, nullable=False)
    input_language = Column(String, default="en")
    extracted_symptoms = Column(JSON, default=list)
    duration_description = Column(String)
    severity = Column(SAEnum(SeverityLevel), nullable=False)
    severity_score = Column(Integer, default=0)
    reasoning_summary = Column(Text)
    recommended_action = Column(Text)
    requires_doctor = Column(Boolean, default=False)
    requires_emergency = Column(Boolean, default=False)
    ai_explanation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    patient = relationship("Patient", back_populates="triage_sessions")
    created_by = relationship("User")
    appointments = relationship("Appointment", back_populates="triage_session")
    followups = relationship("FollowUp", back_populates="triage_session")
    symptoms = relationship("ExtractedSymptom", back_populates="triage_session", cascade="all, delete-orphan")


class ExtractedSymptom(Base):
    __tablename__ = "extracted_symptoms"

    id = Column(Integer, primary_key=True, index=True)
    triage_session_id = Column(Integer, ForeignKey("triage_sessions.id"), nullable=False)
    symptom_name = Column(String, nullable=False)
    severity_hint = Column(String)     # mild / moderate / severe
    duration = Column(String)

    triage_session = relationship("TriageSession", back_populates="symptoms")
