from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.models.medicine import Medicine, MedicineStock
from app.models.user import User
from app.schemas.medicine import (
    MedicineOut, MedicineStockOut, MedicineStockUpdate, RestockRequest
)
from app.utils.dependencies import get_db, get_current_user

router = APIRouter(tags=["Medicines"])


@router.get("/medicines", response_model=List[MedicineOut])
def list_medicines(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Medicine).all()


@router.get("/medicine-stock", response_model=List[MedicineStockOut])
def list_medicine_stock(
    phc_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(MedicineStock)
    if phc_id:
        q = q.filter(MedicineStock.phc_id == phc_id)
    stocks = q.all()
    return [MedicineStockOut.from_orm_with_status(s) for s in stocks]


@router.patch("/medicine-stock/{stock_id}", response_model=MedicineStockOut)
def update_medicine_stock(
    stock_id: int,
    payload: MedicineStockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stock = db.query(MedicineStock).filter(MedicineStock.id == stock_id).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock entry not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(stock, field, value)
    db.commit()
    db.refresh(stock)
    return MedicineStockOut.from_orm_with_status(stock)


@router.post("/medicine-stock/restock-request", status_code=201)
def restock_request(
    payload: RestockRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stock = db.query(MedicineStock).filter(MedicineStock.id == payload.medicine_stock_id).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock entry not found")
    # In production this would create a procurement order; for demo we return acknowledgement
    return {
        "message": "Restock request submitted successfully",
        "medicine_stock_id": payload.medicine_stock_id,
        "requested_quantity": payload.requested_quantity,
        "reason": payload.reason,
        "current_quantity": stock.available_quantity,
    }
