from typing import List, Optional
from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.models.doctor import Doctor, DoctorAvailability
from app.models.appointment import Appointment, AppointmentStatus
from app.models.user import User
from app.schemas.doctor import DoctorOut, DoctorAvailabilityOut, TimeSlot
from app.utils.dependencies import get_db, get_current_user

router = APIRouter(prefix="/doctors", tags=["Doctors"])


@router.get("", response_model=List[DoctorOut])
def list_doctors(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Doctor).all()


@router.get("/{doctor_id}", response_model=DoctorOut)
def get_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


@router.get("/{doctor_id}/availability", response_model=List[DoctorAvailabilityOut])
def get_doctor_availability(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(DoctorAvailability).filter(DoctorAvailability.doctor_id == doctor_id).all()


@router.get("/{doctor_id}/slots", response_model=List[TimeSlot])
def get_doctor_slots(
    doctor_id: int,
    date_str: str = Query(..., alias="date", description="Date in YYYY-MM-DD format"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        target_date = date.fromisoformat(date_str)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")

    day_of_week = target_date.weekday()  # 0=Monday

    avail = db.query(DoctorAvailability).filter(
        DoctorAvailability.doctor_id == doctor_id,
        DoctorAvailability.day_of_week == day_of_week,
    ).first()

    if not avail:
        return []

    # Generate all slots
    start = datetime.strptime(avail.start_time, "%H:%M")
    end = datetime.strptime(avail.end_time, "%H:%M")
    slots = []
    current = start
    while current < end:
        slots.append(current.strftime("%H:%M"))
        current += timedelta(minutes=avail.slot_duration_minutes)

    # Check booked slots
    booked = db.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.scheduled_date == date_str,
        Appointment.status == AppointmentStatus.SCHEDULED,
    ).all()
    booked_times = {a.scheduled_time for a in booked}

    return [TimeSlot(time=t, available=t not in booked_times) for t in slots]
