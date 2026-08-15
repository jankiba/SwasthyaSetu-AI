from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.models.followup import FollowUp, FollowUpStatus
from app.models.user import User
from app.schemas.followup import FollowUpCreate, FollowUpUpdate, FollowUpOut
from app.utils.dependencies import get_db, get_current_user

router = APIRouter(prefix="/followups", tags=["Follow-Ups"])


@router.get("", response_model=List[FollowUpOut])
def list_followups(
    status: Optional[FollowUpStatus] = Query(None),
    asha_id: Optional[int] = Query(None),
    patient_id: Optional[int] = Query(None),
    date_str: Optional[str] = Query(None, alias="date"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(FollowUp)
    if status:
        q = q.filter(FollowUp.status == status)
    if asha_id:
        q = q.filter(FollowUp.assigned_asha_id == asha_id)
    if patient_id:
        q = q.filter(FollowUp.patient_id == patient_id)
    if date_str:
        q = q.filter(FollowUp.scheduled_date == date_str)
    return q.order_by(FollowUp.scheduled_date).all()


@router.post("", response_model=FollowUpOut, status_code=201)
def create_followup(
    payload: FollowUpCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    followup = FollowUp(**payload.model_dump())
    db.add(followup)
    db.commit()
    db.refresh(followup)
    return followup


@router.patch("/{followup_id}", response_model=FollowUpOut)
def update_followup(
    followup_id: int,
    payload: FollowUpUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    followup = db.query(FollowUp).filter(FollowUp.id == followup_id).first()
    if not followup:
        raise HTTPException(status_code=404, detail="Follow-up not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(followup, field, value)
    db.commit()
    db.refresh(followup)
    return followup
