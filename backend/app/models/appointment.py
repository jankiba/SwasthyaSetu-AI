import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.database.connection import Base


class AppointmentStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"


class ConsultationType(str, enum.Enum):
    IN_PERSON = "IN_PERSON"
    VIDEO = "VIDEO"


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    triage_session_id = Column(Integer, ForeignKey("triage_sessions.id"), nullable=True)
    scheduled_date = Column(String, nullable=False)   # YYYY-MM-DD
    scheduled_time = Column(String, nullable=False)   # HH:MM
    duration_minutes = Column(Integer, default=15)
    status = Column(SAEnum(AppointmentStatus), default=AppointmentStatus.SCHEDULED)
    consultation_type = Column(SAEnum(ConsultationType), default=ConsultationType.IN_PERSON)
    notes = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")
    triage_session = relationship("TriageSession", back_populates="appointments")
