from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from app.database.connection import Base


class PHC(Base):
    __tablename__ = "phcs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    district = Column(String, nullable=False)
    address = Column(String)
    phone = Column(String)
    total_beds = Column(Integer, default=30)
    created_at = Column(DateTime, default=datetime.utcnow)
