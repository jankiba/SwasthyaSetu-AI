"""
HealthcareAgentOrchestrator
============================
Central coordinator for all AI agents in the SwasthyaSetu triage pipeline.

run_triage() Pipeline
---------------------
1. VoiceTriageAgent.process()          – symptom extraction
2. SeverityAgent.classify()            – severity classification (with red-flag guardrail)
3. If RED: return emergency response immediately (skip AI explanation)
4. TeleconsultAgent.recommend_specialization() if requires_doctor
5. GraniteService.generate_patient_explanation() – patient-friendly text
6. If severity >= YELLOW and patient has ASHA worker: auto-schedule FollowUp
7. Persist TriageSession to DB
8. Create appropriate notifications
9. Return complete TriageOut response

All agent failures are caught individually; the pipeline degrades gracefully
and always returns a valid (possibly partial) response with a warning field.
"""

import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.agents.voice_triage_agent import VoiceTriageAgent
from app.agents.severity_agent import SeverityAgent
from app.agents.teleconsult_agent import TeleconsultAgent
from app.agents.medicine_followup_agent import MedicineFollowUpAgent
from app.models.followup import FollowUpPriority
from app.models.notification import Notification
from app.models.patient import Patient
from app.models.triage import SeverityLevel, TriageSession
from app.schemas.triage import TriageOut
from app.services.granite_service import granite_service

logger = logging.getLogger(__name__)

MEDICAL_DISCLAIMER = (
    "⚕️ AI-generated preliminary triage only. "
    "This system does not replace a qualified medical professional."
)

# Severity order for comparisons
_SEVERITY_ORDER = ["GREEN", "YELLOW", "ORANGE", "RED"]


def _severity_index(s: str) -> int:
    try:
        return _SEVERITY_ORDER.index(s.upper())
    except ValueError:
        return 0


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

class HealthcareAgentOrchestrator:
    """Coordinates all AI agents through the healthcare triage pipeline."""

    def __init__(self):
        self._voice_agent = VoiceTriageAgent()
        self._severity_agent = SeverityAgent()
        self._teleconsult_agent = TeleconsultAgent()
        self._followup_agent = MedicineFollowUpAgent()

    async def run_triage(
        self,
        raw_input: str,
        language: str,
        patient_id: Optional[int],
        created_by_id: int,
        db: Session,
    ) -> TriageOut:
        """
        Execute the full triage pipeline and persist the result.

        Parameters
        ----------
        raw_input      : Free-form symptom description (text or voice transcript).
        language       : Input language code ("en" / "gu" / "hi" / "auto").
        patient_id     : ID of the patient being triaged (optional for anonymous triage).
        created_by_id  : ID of the user who initiated the triage (ASHA / PHC staff).
        db             : SQLAlchemy database session.

        Returns
        -------
        TriageOut – the persisted triage session as a Pydantic response model.
        """
        ts = datetime.utcnow().isoformat()
        logger.info(
            "[Orchestrator %s] run_triage patient_id=%s lang=%s input_len=%d",
            ts, patient_id, language, len(raw_input),
        )

        warnings: list = []

        # Look up patient if provided; anonymous triage proceeds without one
        patient: Optional[Patient] = None
        if patient_id is not None:
            patient = db.query(Patient).filter(Patient.id == patient_id).first()
            if not patient:
                raise ValueError(f"Patient with id={patient_id} not found.")

        # ----------------------------------------------------------------
        # Step 1 – VoiceTriageAgent: extract symptoms
        # ----------------------------------------------------------------
        try:
            triage_input = self._voice_agent.process(raw_input, language, patient_id)
        except Exception as exc:
            logger.error("[Orchestrator] VoiceTriageAgent failed: %s", exc)
            warnings.append("Symptom extraction failed – using raw input.")
            from app.agents.voice_triage_agent import TriageInput
            triage_input = TriageInput(
                symptoms=["general complaint"],
                duration="not specified",
                language=language or "en",
                additional_info=[],
                normalized_text=raw_input[:500],
                raw_input=raw_input,
            )

        # ----------------------------------------------------------------
        # Step 2 – SeverityAgent: classify severity
        # ----------------------------------------------------------------
        try:
            severity_result = self._severity_agent.classify(triage_input)
        except Exception as exc:
            logger.error("[Orchestrator] SeverityAgent failed: %s", exc)
            warnings.append("Severity classification failed – defaulting to YELLOW.")
            from app.agents.severity_agent import SeverityResult
            severity_result = SeverityResult(
                severity="YELLOW",
                severity_score=5,
                reasoning_summary="Severity classification unavailable.",
                recommended_action=(
                    "Please visit your nearest PHC as a precaution. "
                    "An ASHA worker will follow up with you."
                ),
                requires_doctor=True,
                requires_emergency=False,
            )

        # ----------------------------------------------------------------
        # Step 3 – RED fast-path: skip AI explanation, return immediately
        # ----------------------------------------------------------------
        if severity_result.severity == "RED":
            logger.warning("[Orchestrator] 🚨 RED severity – fast-path emergency response.")
            ai_explanation = (
                "🚨 EMERGENCY ALERT: This patient requires IMMEDIATE medical attention. "
                f"Reason: {severity_result.reasoning_summary} "
                f"{MEDICAL_DISCLAIMER}"
            )
            triage_session = self._save_triage_session(
                db=db,
                patient_id=patient_id,
                raw_input=raw_input,
                language=language or triage_input.language,
                triage_input=triage_input,
                severity_result=severity_result,
                ai_explanation=ai_explanation,
                created_by_id=created_by_id,
            )
            if patient is not None:
                self._create_emergency_notification(db, patient, triage_session)
            return TriageOut.model_validate(triage_session)

        # ----------------------------------------------------------------
        # Step 4 – Specialization recommendation (if doctor needed)
        # ----------------------------------------------------------------
        specialization: Optional[str] = None
        if severity_result.requires_doctor:
            try:
                specialization = self._teleconsult_agent.recommend_specialization(
                    symptoms=triage_input.symptoms,
                    patient_age=patient.age if patient else None,
                )
                logger.info("[Orchestrator] Recommended specialization: %s", specialization)
            except Exception as exc:
                logger.warning("[Orchestrator] Specialization recommendation failed: %s", exc)

        # ----------------------------------------------------------------
        # Step 5 – Patient-friendly explanation
        # ----------------------------------------------------------------
        triage_dict = {
            "severity": severity_result.severity,
            "extracted_symptoms": triage_input.symptoms,
            "recommended_action": severity_result.recommended_action,
        }
        ai_explanation = ""
        try:
            ai_explanation = granite_service.generate_patient_explanation(
                triage_dict, language or triage_input.language
            )
        except Exception as exc:
            logger.warning("[Orchestrator] Patient explanation generation failed: %s", exc)
            ai_explanation = severity_result.recommended_action

        # Always append disclaimer
        if MEDICAL_DISCLAIMER not in ai_explanation:
            ai_explanation = f"{ai_explanation}\n\n{MEDICAL_DISCLAIMER}"

        if specialization:
            ai_explanation += f"\n\n💊 Recommended specialist: {specialization}"

        # ----------------------------------------------------------------
        # Step 6 – Auto-schedule follow-up (YELLOW and above with ASHA worker)
        # ----------------------------------------------------------------
        if (
            patient is not None
            and _severity_index(severity_result.severity) >= _severity_index("YELLOW")
            and patient.assigned_asha_worker_id
        ):
            try:
                priority_map = {
                    "YELLOW": FollowUpPriority.MEDIUM,
                    "ORANGE": FollowUpPriority.HIGH,
                }
                followup_priority = priority_map.get(
                    severity_result.severity, FollowUpPriority.MEDIUM
                )
                days_map = {"YELLOW": 3, "ORANGE": 1}
                days = days_map.get(severity_result.severity, 3)

                self._followup_agent.create_followup(
                    patient_id=patient_id,
                    asha_id=patient.assigned_asha_worker_id,
                    db=db,
                    scheduled_days_from_now=days,
                    priority=followup_priority,
                    reason=f"Post-triage follow-up: {', '.join(triage_input.symptoms[:3])}",
                )
                logger.info(
                    "[Orchestrator] Auto-scheduled follow-up for patient_id=%d priority=%s",
                    patient_id, followup_priority.value,
                )
            except Exception as exc:
                logger.warning("[Orchestrator] Auto follow-up scheduling failed: %s", exc)

        # ----------------------------------------------------------------
        # Step 7 – Persist TriageSession
        # ----------------------------------------------------------------
        triage_session = self._save_triage_session(
            db=db,
            patient_id=patient_id,
            raw_input=raw_input,
            language=language or triage_input.language,
            triage_input=triage_input,
            severity_result=severity_result,
            ai_explanation=ai_explanation,
            created_by_id=created_by_id,
        )

        # ----------------------------------------------------------------
        # Step 8 – Notifications
        # ----------------------------------------------------------------
        if patient is not None:
            try:
                self._create_triage_notifications(db, patient, triage_session, severity_result)
            except Exception as exc:
                logger.warning("[Orchestrator] Notification creation failed: %s", exc)

        if warnings:
            logger.warning("[Orchestrator] Pipeline completed with warnings: %s", warnings)

        logger.info(
            "[Orchestrator] run_triage completed: triage_id=%d severity=%s",
            triage_session.id,
            triage_session.severity.value,
        )

        return TriageOut.model_validate(triage_session)

    # ------------------------------------------------------------------
    # Patient summary
    # ------------------------------------------------------------------

    async def summarize_patient(self, patient_id: int, db: Session) -> str:
        """
        Generate a natural-language summary of a patient's triage history
        using GraniteService.

        Returns the summary string.
        """
        patient = db.query(Patient).filter(Patient.id == patient_id).first()
        if not patient:
            raise ValueError(f"Patient with id={patient_id} not found.")

        triage_sessions = (
            db.query(TriageSession)
            .filter(TriageSession.patient_id == patient_id)
            .order_by(TriageSession.created_at.desc())
            .limit(10)
            .all()
        )

        patient_dict = {
            "id": patient.id,
            "name": patient.name,
            "age": patient.age,
            "sex": patient.sex,
            "village": patient.village,
            "known_conditions": patient.known_conditions,
        }

        triage_history = [
            {
                "created_at": str(t.created_at),
                "severity": t.severity.value,
                "extracted_symptoms": t.extracted_symptoms or [],
                "reasoning_summary": t.reasoning_summary,
            }
            for t in triage_sessions
        ]

        return granite_service.summarize_patient_history(patient_dict, triage_history)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _save_triage_session(
        self,
        db: Session,
        patient_id: int,
        raw_input: str,
        language: str,
        triage_input,
        severity_result,
        ai_explanation: str,
        created_by_id: int,
    ) -> TriageSession:
        """Persist a TriageSession record and return it."""
        session = TriageSession(
            patient_id=patient_id,
            raw_input=raw_input[:2000],
            input_language=language,
            extracted_symptoms=triage_input.symptoms,
            duration_description=triage_input.duration,
            severity=SeverityLevel(severity_result.severity),
            severity_score=severity_result.severity_score,
            reasoning_summary=severity_result.reasoning_summary,
            recommended_action=severity_result.recommended_action,
            requires_doctor=severity_result.requires_doctor,
            requires_emergency=severity_result.requires_emergency,
            ai_explanation=ai_explanation,
            created_by_id=created_by_id,
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    def _create_triage_notifications(
        self,
        db: Session,
        patient: Patient,
        triage_session: TriageSession,
        severity_result,
    ) -> None:
        """Create relevant notifications after a triage session is saved."""
        severity = severity_result.severity

        # Notify ASHA worker if one is assigned
        if patient.assigned_asha_worker_id:
            from app.models.asha_worker import ASHAWorker
            asha = db.query(ASHAWorker).filter(
                ASHAWorker.id == patient.assigned_asha_worker_id
            ).first()
            if asha and asha.user_id:
                notif_type = "ALERT" if severity in ("RED", "ORANGE") else "INFO"
                notif = Notification(
                    user_id=asha.user_id,
                    title=f"Triage Complete – {severity} Severity",
                    message=(
                        f"Patient {patient.name} has been triaged as {severity}. "
                        f"Action: {severity_result.recommended_action[:120]}"
                    ),
                    type=notif_type,
                )
                db.add(notif)
                db.commit()

    def _create_emergency_notification(
        self,
        db: Session,
        patient: Patient,
        triage_session: TriageSession,
    ) -> None:
        """Create high-priority emergency notification for ASHA / patient user."""
        if patient.assigned_asha_worker_id:
            from app.models.asha_worker import ASHAWorker
            asha = db.query(ASHAWorker).filter(
                ASHAWorker.id == patient.assigned_asha_worker_id
            ).first()
            if asha and asha.user_id:
                notif = Notification(
                    user_id=asha.user_id,
                    title="🚨 EMERGENCY – Immediate Action Required",
                    message=(
                        f"Patient {patient.name} has been triaged as RED (EMERGENCY). "
                        "Call 108 immediately or escort the patient to the nearest hospital."
                    ),
                    type="ALERT",
                )
                db.add(notif)
                db.commit()


# Module-level singleton
orchestrator = HealthcareAgentOrchestrator()
