"""
Agent 2 – SeverityAgent
=======================
Classifies the clinical severity of a patient's symptoms.

Design contract
---------------
* Deterministic red-flag rules are ALWAYS checked FIRST and cannot be
  overridden by any AI output.
* Granite output is strictly advisory; it is used only when no red flags
  are present, and is further gated by conservative override rules.
* If Granite is unavailable the agent falls back to the rule-based path.
"""

import logging
from typing import List, Optional

from pydantic import BaseModel

from app.agents.voice_triage_agent import TriageInput
from app.services.granite_service import granite_service

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Output schema
# ---------------------------------------------------------------------------

class SeverityResult(BaseModel):
    severity: str            # GREEN | YELLOW | ORANGE | RED
    severity_score: int      # 1-10
    reasoning_summary: str
    recommended_action: str
    requires_doctor: bool
    requires_emergency: bool
    red_flag_triggered: bool = False
    red_flag_symptom: Optional[str] = None


# ---------------------------------------------------------------------------
# Deterministic red-flag symptom list
# (checked by simple substring match; order does not matter)
# ---------------------------------------------------------------------------

RED_FLAG_SYMPTOMS: List[str] = [
    # Cardiac / respiratory
    "chest pain",
    "chest tightness",
    "difficulty breathing",
    "shortness of breath",
    "breathing difficulty",
    "cannot breathe",
    "can't breathe",
    # Neurological
    "unconscious",
    "unresponsive",
    "loss of consciousness",
    "stroke symptoms",
    "facial drooping",
    "arm weakness",
    "speech difficulty",
    "slurred speech",
    "seizure",
    "convulsions",
    # Bleeding
    "severe bleeding",
    "blood in urine",
    "blood in stool",
    "coughing blood",
    "vomiting blood",
    # Allergic
    "severe allergic reaction",
    "anaphylaxis",
    # Paediatric
    "high fever in infant",
    "infant fever",
    # Environmental / injury
    "snake bite",
    "snakebite",
    "scorpion sting",
    "poisoning",
    "overdose",
    "severe burn",
    "major trauma",
    "head injury",
    "head trauma",
    # Metabolic
    "severe dehydration",
]

_RED_FLAG_SET = frozenset(RED_FLAG_SYMPTOMS)


def _check_red_flags(symptoms: List[str]) -> Optional[str]:
    """
    Check symptom list against the deterministic red-flag list.
    Returns the first matching red-flag string, or None.

    Matching rules (case-insensitive):
    - A red-flag phrase is triggered when it is a substring of a symptom string,
      OR a symptom string is a substring of a red-flag phrase — BUT only when the
      symptom string is at least 8 characters long to prevent single-word false
      positives (e.g. 'fever' should NOT match 'high fever in infant').
    """
    symptoms_lower = [s.lower().strip() for s in symptoms]
    for rf in RED_FLAG_SYMPTOMS:
        for sym in symptoms_lower:
            # Direct containment: symptom contains the red-flag phrase
            if rf in sym:
                return rf
            # Reverse containment: red-flag contains symptom, but only for
            # specific multi-word symptoms (≥8 chars) to avoid 'fever' → 'high fever in infant'
            if len(sym) >= 8 and sym in rf:
                return rf
    return None


# ---------------------------------------------------------------------------
# Recommended action text by severity
# ---------------------------------------------------------------------------

_ACTION_TEXT = {
    "RED": (
        "🚨 EMERGENCY: Call 108 immediately or go to the nearest hospital emergency room. "
        "Do NOT wait or try home remedies."
    ),
    "ORANGE": (
        "⚠️ HIGH PRIORITY: Visit your PHC or nearest doctor TODAY. Do not delay. "
        "If symptoms worsen, call 108."
    ),
    "YELLOW": (
        "🟡 MODERATE: Visit your PHC or ASHA worker within the next 24 hours. "
        "Rest, stay hydrated. Return immediately if symptoms worsen."
    ),
    "GREEN": (
        "✅ MILD: Home management is appropriate. Rest, stay hydrated. "
        "Monitor your symptoms. Visit PHC if condition does not improve in 2-3 days."
    ),
}

_SEVERITY_ORDER = ["GREEN", "YELLOW", "ORANGE", "RED"]


def _bump_up(severity: str) -> str:
    idx = _SEVERITY_ORDER.index(severity)
    return _SEVERITY_ORDER[min(idx + 1, len(_SEVERITY_ORDER) - 1)]


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class SeverityAgent:
    """
    Agent 2: Classifies clinical severity with deterministic safety guarantees.
    """

    def classify(self, triage_input: TriageInput) -> SeverityResult:
        """
        Classify severity of symptoms in *triage_input*.

        1. Deterministic red-flag check (cannot be bypassed).
        2. Granite advisory classification.
        3. Conservative override rules.
        4. Return SeverityResult.
        """
        logger.info(
            "[SeverityAgent] Classifying symptoms=%s duration=%s",
            triage_input.symptoms,
            triage_input.duration,
        )

        # ----------------------------------------------------------------
        # Step 1 – Deterministic red-flag detection
        # ----------------------------------------------------------------
        red_flag = _check_red_flags(triage_input.symptoms)
        if red_flag:
            logger.warning(
                "[SeverityAgent] 🚨 Red-flag detected: '%s' – forcing RED severity", red_flag
            )
            return SeverityResult(
                severity="RED",
                severity_score=10,
                reasoning_summary=(
                    f"Deterministic red-flag rule triggered: '{red_flag}'. "
                    "This severity cannot be downgraded by AI output."
                ),
                recommended_action=_ACTION_TEXT["RED"],
                requires_doctor=True,
                requires_emergency=True,
                red_flag_triggered=True,
                red_flag_symptom=red_flag,
            )

        # ----------------------------------------------------------------
        # Step 2 – Granite advisory classification
        # ----------------------------------------------------------------
        try:
            ai_result = granite_service.classify_severity(
                symptoms=triage_input.symptoms,
                duration=triage_input.duration,
                additional_info=triage_input.additional_info,
            )
            severity: str = ai_result.get("severity", "GREEN").upper()
            score: int = int(ai_result.get("severity_score", 3))
            reasoning: str = ai_result.get("reasoning_summary", "")
            requires_doctor: bool = bool(ai_result.get("requires_doctor", False))
            requires_emergency: bool = bool(ai_result.get("requires_emergency", False))

            # Ensure severity is valid
            if severity not in _SEVERITY_ORDER:
                severity = "GREEN"

        except Exception as exc:
            logger.warning(
                "[SeverityAgent] Granite classification failed (%s) – using rule-based fallback", exc
            )
            severity, score, reasoning, requires_doctor, requires_emergency = (
                self._rule_based_fallback(triage_input.symptoms)
            )

        # ----------------------------------------------------------------
        # Step 3 – Conservative override rules
        # ----------------------------------------------------------------

        # 3a. If AI score >= 7 AND requires_doctor → minimum ORANGE
        if score >= 7 and requires_doctor:
            if _SEVERITY_ORDER.index(severity) < _SEVERITY_ORDER.index("ORANGE"):
                logger.info("[SeverityAgent] Score override: bumping to ORANGE (score=%d)", score)
                severity = "ORANGE"

        # 3b. Uncertainty bump: score 5-6 with multiple symptoms → bump one level
        if 5 <= score <= 6 and len(triage_input.symptoms) >= 3:
            prev = severity
            severity = _bump_up(severity)
            if severity != prev:
                logger.info(
                    "[SeverityAgent] Uncertainty bump: %s → %s (score=%d, symptoms=%d)",
                    prev, severity, score, len(triage_input.symptoms),
                )
                reasoning += " (Bumped up one level due to multiple concurrent symptoms.)"

        # Sync requires_emergency / requires_doctor with final severity
        if severity == "RED":
            requires_emergency = True
            requires_doctor = True
        elif severity == "ORANGE":
            requires_doctor = True

        action = self.get_recommended_action(severity, triage_input.symptoms)

        result = SeverityResult(
            severity=severity,
            severity_score=score,
            reasoning_summary=reasoning,
            recommended_action=action,
            requires_doctor=requires_doctor,
            requires_emergency=requires_emergency,
            red_flag_triggered=False,
        )

        logger.info(
            "[SeverityAgent] Result: severity=%s score=%d requires_doctor=%s",
            result.severity, result.severity_score, result.requires_doctor,
        )
        return result

    def get_recommended_action(self, severity: str, symptoms: List[str]) -> str:
        """Return appropriate next-step recommendation text for the given severity."""
        return _ACTION_TEXT.get(severity.upper(), _ACTION_TEXT["GREEN"])

    # ------------------------------------------------------------------
    # Rule-based fallback (when Granite is fully unavailable)
    # ------------------------------------------------------------------

    def _rule_based_fallback(self, symptoms: List[str]):
        """
        Simple keyword-based severity classification.
        Returns (severity, score, reasoning, requires_doctor, requires_emergency).
        """
        symptom_str = " ".join(symptoms).lower()

        high_keywords = {
            "high fever", "vomiting blood", "blood in stool",
            "severe headache", "severe pain", "jaundice",
        }
        medium_keywords = {
            "fever", "diarrhea", "vomiting", "abdominal pain", "rash",
            "infection", "swelling", "headache", "dizziness", "dehydration", "cough",
        }

        for kw in high_keywords:
            if kw in symptom_str:
                return "ORANGE", 7, f"High-severity symptom '{kw}' detected.", True, False

        for kw in medium_keywords:
            if kw in symptom_str:
                return "YELLOW", 4, f"Moderate symptom '{kw}' detected.", True, False

        return "GREEN", 2, "No critical symptoms detected by rule-based classifier.", False, False
