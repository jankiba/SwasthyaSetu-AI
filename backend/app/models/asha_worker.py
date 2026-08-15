from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.database.connection import Base


class ASHAWorker(Base):
    __tablename__ = "asha_workers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String, nullable=False)
    phone = Column(String)
    village = Column(String)
    district = Column(String)
    phc_id = Column(Integer, ForeignKey("phcs.id"), nullable=True)
    assigned_villages = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    phc = relationship("PHC")
    patients = relationship("Patient", back_populates="assigned_asha_worker")
    followups = relationship("FollowUp", back_populates="assigned_asha")
