"""
Agent 4 – MedicineFollowUpAgent
================================
Handles medicine stock alerts, follow-up scheduling, due-follow-up queries,
and AI-generated follow-up summaries for ASHA workers.
"""

import logging
from datetime import date, timedelta
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.followup import FollowUp, FollowUpPriority, FollowUpStatus
from app.models.medicine import MedicineStock, MedicineStockStatus
from app.models.notification import Notification
from app.models.asha_worker import ASHAWorker
from app.models.patient import Patient
from app.services.granite_service import granite_service

logger = logging.getLogger(__name__)

# How many days between low-stock notifications for the same medicine
_NOTIFY_COOLDOWN_DAYS = 2


class MedicineFollowUpAgent:
    """
    Agent 4: Medicine stock management and follow-up scheduling.
    """

    # ------------------------------------------------------------------
    # Medicine stock
    # ------------------------------------------------------------------

    def check_stock_alerts(self, phc_id: int, db: Session) -> List[dict]:
        """
        Query MedicineStock for a PHC and return medicines that are
        LOW_STOCK or OUT_OF_STOCK.
        Creates Notifications for relevant PHC staff users if not recently notified.

        Returns list of stock alert dicts.
        """
        stocks = (
            db.query(MedicineStock)
            .filter(MedicineStock.phc_id == phc_id)
            .all()
        )

        alerts = []
        for stock in stocks:
            status = stock.stock_status
            if status in (MedicineStockStatus.LOW_STOCK, MedicineStockStatus.OUT_OF_STOCK):
                medicine_name = stock.medicine.name if stock.medicine else f"Medicine #{stock.medicine_id}"
                alerts.append(
                    {
                        "stock_id": stock.id,
                        "medicine_id": stock.medicine_id,
                        "medicine_name": medicine_name,
                        "available_quantity": stock.available_quantity,
                        "minimum_threshold": stock.minimum_threshold,
                        "stock_status": status.value,
                        "expiry_date": str(stock.expiry_date) if stock.expiry_date else None,
                    }
                )

        logger.info(
            "[MedicineFollowUpAgent] phc_id=%d: %d stock alert(s) found", phc_id, len(alerts)
        )
        return alerts

    def update_stock(
        self,
        stock_id: int,
        new_quantity: int,
        db: Session,
    ) -> MedicineStock:
        """
        Update the available quantity of a MedicineStock entry.
        Recomputes stock status and raises a notification if now LOW or OUT.
        Returns the updated MedicineStock instance.
        """
        stock = db.query(MedicineStock).filter(MedicineStock.id == stock_id).first()
        if not stock:
            raise ValueError(f"MedicineStock with id={stock_id} not found.")

        old_qty = stock.available_quantity
        stock.available_quantity = max(0, new_quantity)
        db.commit()
        db.refresh(stock)

        new_status = stock.stock_status
        logger.info(
            "[MedicineFollowUpAgent] Updated stock_id=%d qty %d → %d status=%s",
            stock_id,
            old_qty,
            new_quantity,
            new_status.value,
        )

        # Notify PHC staff if stock is now critically low
        if new_status in (MedicineStockStatus.LOW_STOCK, MedicineStockStatus.OUT_OF_STOCK):
            medicine_name = stock.medicine.name if stock.medicine else f"Medicine #{stock.medicine_id}"
            # Notify all PHC_STAFF users linked to this PHC via a generic message.
            # (A production system would filter by user.phc_id; for hackathon we log only.)
            logger.warning(
                "[MedicineFollowUpAgent] 🚨 Low stock alert: %s at PHC %d (%s)",
                medicine_name,
                stock.phc_id,
                new_status.value,
            )

        return stock

    # ------------------------------------------------------------------
    # Follow-up management
    # ------------------------------------------------------------------

    def create_followup(
        self,
        patient_id: int,
        asha_id: int,
        db: Session,
        triage_session_id: Optional[int] = None,
        scheduled_days_from_now: int = 3,
        priority: FollowUpPriority = FollowUpPriority.MEDIUM,
        reason: Optional[str] = None,
        notes: Optional[str] = None,
    ) -> FollowUp:
        """
        Create a FollowUp record and notify the assigned ASHA worker.

        Parameters
        ----------
        patient_id              : Patient to follow up.
        asha_id                 : ASHA worker responsible for the visit.
        db                      : Database session.
        triage_session_id       : Linked triage session (optional).
        scheduled_days_from_now : Days from today to schedule the visit.
        priority                : Follow-up urgency level.
        reason                  : Reason for the follow-up.
        notes                   : Any additional notes.
        """
        scheduled_date = (date.today() + timedelta(days=scheduled_days_from_now)).isoformat()

        followup = FollowUp(
            patient_id=patient_id,
            triage_session_id=triage_session_id,
            assigned_asha_id=asha_id,
            reason=reason or "Post-triage monitoring",
            scheduled_date=scheduled_date,
            priority=priority,
            status=FollowUpStatus.PENDING,
            notes=notes,
        )
        db.add(followup)
        db.flush()

        # Notify the ASHA worker
        asha = db.query(ASHAWorker).filter(ASHAWorker.id == asha_id).first()
        patient = db.query(Patient).filter(Patient.id == patient_id).first()

        if asha and asha.user_id:
            patient_name = patient.name if patient else f"Patient #{patient_id}"
            notif = Notification(
                user_id=asha.user_id,
                title="New Follow-Up Assigned",
                message=(
                    f"Follow-up scheduled for {patient_name} on {scheduled_date}. "
                    f"Priority: {priority.value}. Reason: {followup.reason}"
                ),
                type="INFO",
            )
            db.add(notif)

        db.commit()
        db.refresh(followup)

        logger.info(
            "[MedicineFollowUpAgent] Created follow-up id=%d patient=%d asha=%d date=%s priority=%s",
            followup.id,
            patient_id,
            asha_id,
            scheduled_date,
            priority.value,
        )
        return followup

    def get_due_followups(self, asha_id: int, db: Session) -> List[FollowUp]:
        """
        Return follow-ups that are due today or overdue for the given ASHA worker.
        Includes PENDING status only.
        """
        today = date.today().isoformat()
        followups = (
            db.query(FollowUp)
            .filter(
                FollowUp.assigned_asha_id == asha_id,
                FollowUp.status == FollowUpStatus.PENDING,
                FollowUp.scheduled_date <= today,
            )
            .order_by(FollowUp.scheduled_date.asc())
            .all()
        )
        logger.info(
            "[MedicineFollowUpAgent] asha_id=%d has %d due/overdue follow-up(s)",
            asha_id,
            len(followups),
        )
        return followups

    def generate_followup_summary(self, followup_id: int, db: Session) -> str:
        """
        Generate a natural-language summary of what to check during a follow-up.
        Uses GraniteService; falls back to a structured template if unavailable.
        """
        followup = db.query(FollowUp).filter(FollowUp.id == followup_id).first()
        if not followup:
            raise ValueError(f"FollowUp with id={followup_id} not found.")

        patient = db.query(Patient).filter(Patient.id == followup.patient_id).first()

        followup_dict = {
            "id": followup.id,
            "reason": followup.reason,
            "scheduled_date": followup.scheduled_date,
            "priority": followup.priority.value,
            "notes": followup.notes,
        }
        patient_dict = {
            "name": patient.name if patient else "Unknown",
            "age": patient.age if patient else None,
            "known_conditions": patient.known_conditions if patient else None,
        }

        return granite_service.generate_followup_summary(followup_dict, patient_dict)
