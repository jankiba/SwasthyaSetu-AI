from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date
from app.models.medicine import MedicineStockStatus


class MedicineOut(BaseModel):
    id: int
    name: str
    generic_name: Optional[str] = None
    category: Optional[str] = None
    unit: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


class MedicineStockOut(BaseModel):
    id: int
    medicine_id: int
    phc_id: int
    available_quantity: int
    minimum_threshold: int
    expiry_date: Optional[date] = None
    last_updated: Optional[datetime] = None
    stock_status: MedicineStockStatus
    medicine: Optional[MedicineOut] = None

    class Config:
        from_attributes = True

    @classmethod
    def from_orm_with_status(cls, obj):
        data = {
            "id": obj.id,
            "medicine_id": obj.medicine_id,
            "phc_id": obj.phc_id,
            "available_quantity": obj.available_quantity,
            "minimum_threshold": obj.minimum_threshold,
            "expiry_date": obj.expiry_date,
            "last_updated": obj.last_updated,
            "stock_status": obj.stock_status,
            "medicine": obj.medicine,
        }
        return cls(**data)


class MedicineStockUpdate(BaseModel):
    available_quantity: Optional[int] = None
    minimum_threshold: Optional[int] = None
    expiry_date: Optional[date] = None


class RestockRequest(BaseModel):
    medicine_stock_id: int
    requested_quantity: int
    reason: Optional[str] = None
