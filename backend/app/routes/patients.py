from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.models.triage import TriageSession
from app.models.appointment import Appointment
from app.models.followup import FollowUp
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientUpdate, PatientOut
from app.schemas.triage import TriageOut
from app.schemas.appointment import AppointmentOut
from app.schemas.followup import FollowUpOut
from app.utils.dependencies import get_db, get_current_user

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("", response_model=List[PatientOut])
def list_patients(
    village: Optional[str] = Query(None),
    asha_worker_id: Optional[int] = Query(None),
    phc_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Patient)
    if village:
        q = q.filter(Patient.village.ilike(f"%{village}%"))
    if asha_worker_id:
        q = q.filter(Patient.assigned_asha_worker_id == asha_worker_id)
    if phc_id:
        q = q.filter(Patient.phc_id == phc_id)
    return q.all()


@router.post("", response_model=PatientOut, status_code=201)
def create_patient(
    payload: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = Patient(**payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient


@router.put("/{patient_id}", response_model=PatientOut)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/{patient_id}/triage-history", response_model=List[TriageOut])
def get_patient_triage_history(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(TriageSession).filter(TriageSession.patient_id == patient_id)\
        .order_by(TriageSession.created_at.desc()).all()


@router.get("/{patient_id}/appointments", response_model=List[AppointmentOut])
def get_patient_appointments(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Appointment).filter(Appointment.patient_id == patient_id)\
        .order_by(Appointment.scheduled_date.desc()).all()


@router.get("/{patient_id}/followups", response_model=List[FollowUpOut])
def get_patient_followups(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(FollowUp).filter(FollowUp.patient_id == patient_id)\
        .order_by(FollowUp.scheduled_date.desc()).all()
