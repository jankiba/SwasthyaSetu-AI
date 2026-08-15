"""
AI-specific routes for SwasthyaSetu AI.

Endpoints
---------
POST /api/ai/summarize-patient   – AI-generated patient history summary
POST /api/ai/followup-summary    – AI-generated follow-up visit checklist
POST /api/ai/stock-analysis      – AI medicine stock analysis for a PHC
"""

import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.agents.orchestrator import orchestrator
from app.agents.medicine_followup_agent import MedicineFollowUpAgent
from app.models.medicine import MedicineStock
from app.models.user import UserRole
from app.services.granite_service import granite_service
from app.utils.dependencies import get_db, require_roles

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI"])

_allowed_roles = require_roles(UserRole.ASHA_WORKER, UserRole.PHC_STAFF, UserRole.ADMIN)

# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class SummarizePatientRequest(BaseModel):
    patient_id: int


class SummarizePatientResponse(BaseModel):
    summary: str
    patient_id: int


class FollowupSummaryRequest(BaseModel):
    followup_id: int


class FollowupSummaryResponse(BaseModel):
    summary: str
    followup_id: int


class StockAnalysisRequest(BaseModel):
    phc_id: int


class StockAnalysisResponse(BaseModel):
    analysis: str
    priority_medicines: List[str]
    critical_count: int
    low_count: int
    phc_id: int


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/summarize-patient", response_model=SummarizePatientResponse)
async def summarize_patient(
    payload: SummarizePatientRequest,
    db: Session = Depends(get_db),
    _current_user=Depends(_allowed_roles),
):
    """
    Generate a concise AI summary of a patient's health history and recent
    triage sessions. Intended for ASHA workers before a home visit.
    """
    try:
        summary = await orchestrator.summarize_patient(
            patient_id=payload.patient_id,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        logger.error("[AI Route] summarize_patient error: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="Patient summary generation failed. Please try again.",
        )

    return SummarizePatientResponse(
        summary=summary,
        patient_id=payload.patient_id,
    )


@router.post("/followup-summary", response_model=FollowupSummaryResponse)
async def followup_summary(
    payload: FollowupSummaryRequest,
    db: Session = Depends(get_db),
    _current_user=Depends(_allowed_roles),
):
    """
    Generate a natural-language checklist for a specific follow-up visit.
    Returns what the ASHA worker should assess and ask the patient.
    """
    agent = MedicineFollowUpAgent()
    try:
        summary = agent.generate_followup_summary(
            followup_id=payload.followup_id,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        logger.error("[AI Route] followup_summary error: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="Follow-up summary generation failed. Please try again.",
        )

    return FollowupSummaryResponse(
        summary=summary,
        followup_id=payload.followup_id,
    )


@router.post("/stock-analysis", response_model=StockAnalysisResponse)
async def stock_analysis(
    payload: StockAnalysisRequest,
    db: Session = Depends(get_db),
    _current_user=Depends(_allowed_roles),
):
    """
    Analyse medicine stock levels for a PHC using AI.
    Returns a prioritised restocking recommendation and overall assessment.
    """
    # Fetch stock data from DB
    stocks = (
        db.query(MedicineStock)
        .filter(MedicineStock.phc_id == payload.phc_id)
        .all()
    )

    stock_data = [
        {
            "medicine_name": s.medicine.name if s.medicine else f"Medicine #{s.medicine_id}",
            "available_quantity": s.available_quantity,
            "minimum_threshold": s.minimum_threshold,
            "stock_status": s.stock_status.value,
            "expiry_date": str(s.expiry_date) if s.expiry_date else None,
        }
        for s in stocks
    ]

    try:
        result = granite_service.assess_medicine_needs(stock_data)
    except Exception as exc:
        logger.error("[AI Route] stock_analysis error: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="Stock analysis failed. Please try again.",
        )

    return StockAnalysisResponse(
        analysis=result.get("analysis", ""),
        priority_medicines=result.get("priority_medicines", []),
        critical_count=result.get("critical_count", 0),
        low_count=result.get("low_count", 0),
        phc_id=payload.phc_id,
    )
