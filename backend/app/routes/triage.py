import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.orchestrator import orchestrator
from app.models.triage import TriageSession
from app.models.user import User
from app.schemas.triage import TriageRequest, TriageOut
from app.utils.dependencies import get_db, get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/triage", tags=["Triage"])


@router.post("", response_model=TriageOut, status_code=201)
async def run_triage(
    payload: TriageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Run the full AI-powered triage pipeline for a patient.

    Uses the HealthcareAgentOrchestrator which chains:
      VoiceTriageAgent → SeverityAgent → TeleconsultAgent → MedicineFollowUpAgent
    with deterministic red-flag guardrails and IBM Granite LLM enhancement.
    """
    try:
        triage_out = await orchestrator.run_triage(
            raw_input=payload.raw_input,
            language=payload.input_language,
            patient_id=payload.patient_id,
            created_by_id=current_user.id,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        logger.error("[TriageRoute] Orchestrator error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Triage pipeline encountered an error. Please try again.",
        )

    return triage_out


@router.get("/patient/{patient_id}", response_model=List[TriageOut])
def get_patient_triage(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(TriageSession).filter(TriageSession.patient_id == patient_id)\
        .order_by(TriageSession.created_at.desc()).all()


@router.get("/{triage_id}", response_model=TriageOut)
def get_triage_session(
    triage_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(TriageSession).filter(TriageSession.id == triage_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Triage session not found")
    return session
