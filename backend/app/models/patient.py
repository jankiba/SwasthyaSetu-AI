from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database.connection import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    sex = Column(String, nullable=False)          # "M" / "F" / "Other"
    village = Column(String)
    district = Column(String)
    phone = Column(String)
    preferred_language = Column(String, default="en")  # "en" / "gu"
    assigned_asha_worker_id = Column(Integer, ForeignKey("asha_workers.id"), nullable=True)
    phc_id = Column(Integer, ForeignKey("phcs.id"), nullable=True)
    blood_group = Column(String)
    known_conditions = Column(String)             # comma-separated or JSON string
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    assigned_asha_worker = relationship("ASHAWorker", back_populates="patients")
    phc = relationship("PHC")
    triage_sessions = relationship("TriageSession", back_populates="patient")
    appointments = relationship("Appointment", back_populates="patient")
    followups = relationship("FollowUp", back_populates="patient")
