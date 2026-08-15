"""
Agent 3 – TeleconsultAgent
==========================
Handles doctor discovery, slot generation, appointment booking, and
specialization recommendation for teleconsultation workflows.
"""

import logging
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.appointment import Appointment, AppointmentStatus
from app.models.doctor import Doctor, DoctorAvailability
from app.models.notification import Notification
from app.models.patient import Patient

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Symptom category → specialization mapping
# ---------------------------------------------------------------------------

_SYMPTOM_SPECIALIZATION: Dict[str, str] = {
    # Dermatology
    "skin rash": "Dermatologist",
    "rash": "Dermatologist",
    "eczema": "Dermatologist",
    "itching": "Dermatologist",
    # Gynaecology / obstetrics
    "menstrual": "Gynecologist",
    "pregnancy": "Gynecologist",
    "vaginal": "Gynecologist",
    "obstetric": "Gynecologist",
    # Orthopaedics
    "bone pain": "Orthopedician",
    "joint pain": "Orthopedician",
    "fracture": "Orthopedician",
    "sprain": "Orthopedician",
    # ENT
    "ear pain": "ENT Specialist",
    "throat pain": "ENT Specialist",
    "sore throat": "ENT Specialist",
    "ear infection": "ENT Specialist",
    # Ophthalmology
    "eye pain": "Ophthalmologist",
    "blurred vision": "Ophthalmologist",
    "eye infection": "Ophthalmologist",
    # Psychiatry / neurology
    "anxiety": "Psychiatrist",
    "depression": "Psychiatrist",
    "seizure": "Neurologist",
    "convulsions": "Neurologist",
    "stroke": "Neurologist",
    # Cardiology
    "chest pain": "Cardiologist",
    "heart": "Cardiologist",
    # General
    "fever": "General Physician",
    "cough": "General Physician",
    "cold": "General Physician",
}

_PAEDIATRIC_AGE_LIMIT = 14  # years


class TeleconsultAgent:
    """
    Agent 3: Doctor lookup, slot generation, appointment booking, and
    specialization recommendation.
    """

    # ------------------------------------------------------------------
    # Doctor discovery
    # ------------------------------------------------------------------

    def get_available_doctors(
        self,
        specialization: Optional[str],
        db: Session,
    ) -> List[dict]:
        """
        Query active doctors, optionally filtering by specialization.
        Returns a list of doctor dicts suitable for API responses.
        """
        query = db.query(Doctor).filter(Doctor.is_available == True)  # noqa: E712
        if specialization:
            query = query.filter(
                Doctor.specialization.ilike(f"%{specialization}%")
            )
        doctors = query.all()

        result = []
        for d in doctors:
            result.append(
                {
                    "id": d.id,
                    "name": d.name,
                    "specialization": d.specialization,
                    "phone": d.phone,
                    "email": d.email,
                    "years_experience": d.years_experience,
                    "languages": d.languages or [],
                }
            )
        logger.info(
            "[TeleconsultAgent] Found %d available doctors (specialization=%s)",
            len(result),
            specialization,
        )
        return result

    # ------------------------------------------------------------------
    # Slot generation
    # ------------------------------------------------------------------

    def get_available_slots(
        self,
        doctor_id: int,
        date_str: str,   # YYYY-MM-DD
        db: Session,
    ) -> List[dict]:
        """
        Generate time slots for a doctor on a given date.
        Excludes already-booked SCHEDULED appointments.

        Returns list of {"time": "HH:MM", "available": bool}.
        """
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            logger.warning("[TeleconsultAgent] Invalid date format: %s", date_str)
            return []

        day_of_week = target_date.weekday()  # 0=Monday … 6=Sunday

        availability = (
            db.query(DoctorAvailability)
            .filter(
                DoctorAvailability.doctor_id == doctor_id,
                DoctorAvailability.day_of_week == day_of_week,
            )
            .first()
        )

        if not availability:
            logger.info(
                "[TeleconsultAgent] No availability for doctor_id=%d on %s (weekday=%d)",
                doctor_id,
                date_str,
                day_of_week,
            )
            return []

        # Generate all slots
        try:
            start_h, start_m = map(int, availability.start_time.split(":"))
            end_h, end_m = map(int, availability.end_time.split(":"))
        except (ValueError, AttributeError) as exc:
            logger.error("[TeleconsultAgent] Bad availability time format: %s", exc)
            return []

        slot_duration = availability.slot_duration_minutes or 15
        current = datetime.combine(target_date, datetime.min.time()).replace(
            hour=start_h, minute=start_m
        )
        end_dt = datetime.combine(target_date, datetime.min.time()).replace(
            hour=end_h, minute=end_m
        )

        all_slots: List[str] = []
        while current < end_dt:
            all_slots.append(current.strftime("%H:%M"))
            current += timedelta(minutes=slot_duration)

        # Find booked slots for this doctor on this date
        booked = (
            db.query(Appointment.scheduled_time)
            .filter(
                Appointment.doctor_id == doctor_id,
                Appointment.scheduled_date == date_str,
                Appointment.status == AppointmentStatus.SCHEDULED,
            )
            .all()
        )
        booked_times = {row.scheduled_time for row in booked}

        return [
            {"time": slot, "available": slot not in booked_times}
            for slot in all_slots
        ]

    # ------------------------------------------------------------------
    # Appointment booking
    # ------------------------------------------------------------------

    def book_appointment(
        self,
        patient_id: int,
        doctor_id: int,
        date_str: str,
        time_str: str,
        db: Session,
        triage_session_id: Optional[int] = None,
        notes: Optional[str] = None,
    ) -> Appointment:
        """
        Create an Appointment record and notify the patient.
        Returns the newly created Appointment.
        """
        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            triage_session_id=triage_session_id,
            scheduled_date=date_str,
            scheduled_time=time_str,
            status=AppointmentStatus.SCHEDULED,
            notes=notes,
        )
        db.add(appointment)
        db.flush()  # get appointment.id before commit

        # Notify the patient's user account (if present)
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()

        if patient and patient.user_id:
            notif = Notification(
                user_id=patient.user_id,
                title="Appointment Scheduled",
                message=(
                    f"Your appointment with Dr. {doctor.name if doctor else 'Unknown'} "
                    f"is scheduled for {date_str} at {time_str}."
                ),
                type="SUCCESS",
            )
            db.add(notif)

        db.commit()
        db.refresh(appointment)

        logger.info(
            "[TeleconsultAgent] Booked appointment id=%d patient=%d doctor=%d %s %s",
            appointment.id,
            patient_id,
            doctor_id,
            date_str,
            time_str,
        )
        return appointment

    # ------------------------------------------------------------------
    # Specialization recommendation
    # ------------------------------------------------------------------

    def recommend_specialization(
        self,
        symptoms: List[str],
        patient_age: Optional[int] = None,
    ) -> str:
        """
        Rule-based specialization recommendation.
        Falls back to 'General Physician' when no specific match found.
        """
        # Paediatric age check
        if patient_age is not None and patient_age <= _PAEDIATRIC_AGE_LIMIT:
            logger.info(
                "[TeleconsultAgent] Patient age %d → recommending Pediatrician", patient_age
            )
            return "Pediatrician"

        symptoms_lower = [s.lower() for s in symptoms]

        for symptom in symptoms_lower:
            for keyword, specialization in _SYMPTOM_SPECIALIZATION.items():
                if keyword in symptom or symptom in keyword:
                    logger.info(
                        "[TeleconsultAgent] Matched '%s' → %s", symptom, specialization
                    )
                    return specialization

        return "General Physician"
