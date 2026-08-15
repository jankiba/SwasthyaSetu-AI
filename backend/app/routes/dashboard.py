from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.models.asha_worker import ASHAWorker
from app.models.doctor import Doctor
from app.models.triage import TriageSession, SeverityLevel
from app.models.appointment import Appointment, AppointmentStatus
from app.models.medicine import MedicineStock
from app.models.followup import FollowUp, FollowUpStatus, FollowUpPriority
from app.models.user import User, UserRole
from app.schemas.dashboard import ASHADashboard, PHCDashboard, PatientDashboard
from app.utils.dependencies import get_db, get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

today_str = lambda: date.today().isoformat()
week_start = lambda: (date.today() - timedelta(days=date.today().weekday())).isoformat()
week_end = lambda: (date.today() + timedelta(days=6 - date.today().weekday())).isoformat()


@router.get("/asha", response_model=ASHADashboard)
def asha_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    asha = db.query(ASHAWorker).filter(ASHAWorker.user_id == current_user.id).first()
    if not asha:
        raise HTTPException(status_code=404, detail="ASHA worker profile not found")

    total_patients = db.query(Patient).filter(Patient.assigned_asha_worker_id == asha.id).count()

    pending_followups = db.query(FollowUp).filter(
        FollowUp.assigned_asha_id == asha.id,
        FollowUp.status == FollowUpStatus.PENDING,
    ).count()

    overdue_followups = db.query(FollowUp).filter(
        FollowUp.assigned_asha_id == asha.id,
        FollowUp.status == FollowUpStatus.PENDING,
        FollowUp.scheduled_date < today_str(),
    ).count()

    week_start_s = week_start()
    week_end_s = week_end()
    completed_this_week = db.query(FollowUp).filter(
        FollowUp.assigned_asha_id == asha.id,
        FollowUp.status == FollowUpStatus.COMPLETED,
        FollowUp.scheduled_date >= week_start_s,
        FollowUp.scheduled_date <= week_end_s,
    ).count()

    # Patient IDs under this ASHA
    patient_ids = [p.id for p in db.query(Patient.id).filter(Patient.assigned_asha_worker_id == asha.id).all()]

    recent_triage_count = db.query(TriageSession).filter(
        TriageSession.patient_id.in_(patient_ids),
        TriageSession.created_at >= (date.today() - timedelta(days=7)).isoformat(),
    ).count() if patient_ids else 0

    urgent_cases = db.query(FollowUp).filter(
        FollowUp.assigned_asha_id == asha.id,
        FollowUp.status == FollowUpStatus.PENDING,
        FollowUp.priority.in_([FollowUpPriority.HIGH, FollowUpPriority.URGENT]),
    ).count()

    return ASHADashboard(
        total_patients=total_patients,
        pending_followups=pending_followups,
        overdue_followups=overdue_followups,
        completed_followups_this_week=completed_this_week,
        recent_triage_count=recent_triage_count,
        urgent_cases=urgent_cases,
    )


@router.get("/phc", response_model=PHCDashboard)
def phc_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total_patients = db.query(Patient).count()
    total_doctors = db.query(Doctor).filter(Doctor.is_available == True).count()

    today_s = today_str()
    appointments_today = db.query(Appointment).filter(
        Appointment.scheduled_date == today_s,
        Appointment.status == AppointmentStatus.SCHEDULED,
    ).count()

    week_start_s = week_start()
    week_end_s = week_end()
    appointments_this_week = db.query(Appointment).filter(
        Appointment.scheduled_date >= week_start_s,
        Appointment.scheduled_date <= week_end_s,
    ).count()

    all_stock = db.query(MedicineStock).all()
    low_stock = sum(1 for s in all_stock if s.stock_status.value == "LOW_STOCK")
    out_of_stock = sum(1 for s in all_stock if s.stock_status.value == "OUT_OF_STOCK")

    pending_followups = db.query(FollowUp).filter(FollowUp.status == FollowUpStatus.PENDING).count()

    severity_counts = {}
    for level in SeverityLevel:
        cnt = db.query(TriageSession).filter(TriageSession.severity == level).count()
        severity_counts[level.value] = cnt

    return PHCDashboard(
        total_patients=total_patients,
        total_doctors=total_doctors,
        appointments_today=appointments_today,
        appointments_this_week=appointments_this_week,
        low_stock_medicines=low_stock,
        out_of_stock_medicines=out_of_stock,
        pending_followups=pending_followups,
        triage_by_severity=severity_counts,
    )


@router.get("/patient", response_model=PatientDashboard)
def patient_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    total_triage = db.query(TriageSession).filter(TriageSession.patient_id == patient.id).count()

    today_s = today_str()
    upcoming_appointments = db.query(Appointment).filter(
        Appointment.patient_id == patient.id,
        Appointment.scheduled_date >= today_s,
        Appointment.status == AppointmentStatus.SCHEDULED,
    ).count()

    pending_followups = db.query(FollowUp).filter(
        FollowUp.patient_id == patient.id,
        FollowUp.status == FollowUpStatus.PENDING,
    ).count()

    last_triage = db.query(TriageSession).filter(TriageSession.patient_id == patient.id)\
        .order_by(TriageSession.created_at.desc()).first()

    return PatientDashboard(
        patient_name=patient.name,
        total_triage_sessions=total_triage,
        upcoming_appointments=upcoming_appointments,
        pending_followups=pending_followups,
        last_triage_severity=last_triage.severity.value if last_triage else None,
        last_triage_date=last_triage.created_at.strftime("%Y-%m-%d") if last_triage else None,
    )
