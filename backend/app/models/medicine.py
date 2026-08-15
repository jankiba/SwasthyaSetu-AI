import enum
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from app.database.connection import Base


class MedicineStockStatus(str, enum.Enum):
    IN_STOCK = "IN_STOCK"
    LOW_STOCK = "LOW_STOCK"
    OUT_OF_STOCK = "OUT_OF_STOCK"


class Medicine(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    generic_name = Column(String)
    category = Column(String)
    unit = Column(String, default="tablets")
    description = Column(String)

    stock_entries = relationship("MedicineStock", back_populates="medicine")


class MedicineStock(Base):
    __tablename__ = "medicine_stock"

    id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    phc_id = Column(Integer, ForeignKey("phcs.id"), nullable=False)
    available_quantity = Column(Integer, default=0)
    minimum_threshold = Column(Integer, default=20)
    expiry_date = Column(Date, nullable=True)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    medicine = relationship("Medicine", back_populates="stock_entries")
    phc = relationship("PHC")

    @property
    def stock_status(self) -> MedicineStockStatus:
        if self.available_quantity == 0:
            return MedicineStockStatus.OUT_OF_STOCK
        elif self.available_quantity <= self.minimum_threshold:
            return MedicineStockStatus.LOW_STOCK
        return MedicineStockStatus.IN_STOCK
