"""
Agent 1 – VoiceTriageAgent
==========================
Converts raw patient input (text from voice or typed) into a structured
TriageInput Pydantic model.

Pipeline
--------
1. Sanitize and clean the input text.
2. Detect language if not provided (Gujarati Unicode range heuristic).
3. Apply Gujarati→English symptom pre-mapping (pre-processing + fallback).
4. Call GraniteService.extract_symptoms() for deeper NLP extraction.
5. Merge and deduplicate results, validate with Pydantic.
6. Return a TriageInput instance ready for SeverityAgent.
"""

import logging
import re
from typing import List, Optional

from pydantic import BaseModel, field_validator

from app.services.granite_service import granite_service

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Output schema
# ---------------------------------------------------------------------------

class TriageInput(BaseModel):
    """Structured output of the VoiceTriageAgent."""
    symptoms: List[str]
    duration: str
    language: str
    additional_info: List[str]
    normalized_text: str
    raw_input: str

    @field_validator("symptoms", mode="before")
    @classmethod
    def deduplicate(cls, v):
        seen = set()
        result = []
        for item in (v or []):
            key = item.lower().strip()
            if key and key not in seen:
                seen.add(key)
                result.append(item.strip())
        return result


# ---------------------------------------------------------------------------
# Gujarati → English symptom mapping
# ---------------------------------------------------------------------------

# Each entry: (list_of_gujarati_trigger_words, canonical_english_name, is_red_flag)
_GUJARATI_SYMPTOM_MAP = [
    # Red-flag symptoms first
    (["sans leva takleef", "sans ni takleef", "saans", "breathin"], "breathing difficulty", True),
    (["chhati ma dard", "chhati dard", "chest dard"], "chest pain", True),
    (["behosh", "behoshi"], "unconscious", True),
    (["lahi", "lahoo", "blood"], "bleeding", False),
    (["aankhi nathi aavti", "aankhi"], "blurred vision", False),

    # Common symptoms
    (["taav", "tav", "bukhar", "fever"], "fever", False),
    (["mathu dukhe", "mathu", "sir dard", "headache"], "headache", False),
    (["khasi", "khansi", "cough"], "cough", False),
    (["ulsas", "ulti", "vomit", "nausea", "ji gamvu"], "vomiting", False),
    (["pet dard", "pet ma dard", "stomach", "abdomen"], "stomach pain", False),
    (["dast", "diarrhea", "loose motion"], "diarrhea", False),
    (["thakaan", "thak", "tired", "weakness"], "fatigue", False),
    (["rash", "daag", "skin"], "skin rash", False),
    (["sujan", "swelling"], "swelling", False),
    (["dizzy", "chakkar"], "dizziness", False),
    (["bhukh nathi", "appetite"], "loss of appetite", False),
]


def _apply_gujarati_mapping(text: str) -> List[str]:
    """
    Simple keyword scan to identify symptoms from Gujarati/Hindi/mixed input.
    Returns a list of canonical English symptom names found.
    """
    text_lower = text.lower()
    found: List[str] = []
    for triggers, canonical, _ in _GUJARATI_SYMPTOM_MAP:
        if any(trigger in text_lower for trigger in triggers):
            found.append(canonical)
    return found


def _detect_language(text: str) -> str:
    """
    Detect language from Unicode character ranges.
    Returns "gu" for Gujarati script, "hi" for Devanagari, else "en".
    """
    gujarati_chars = sum(1 for c in text if "\u0A80" <= c <= "\u0AFF")
    devanagari_chars = sum(1 for c in text if "\u0900" <= c <= "\u097F")
    total = len(text)
    if total == 0:
        return "en"
    if gujarati_chars / total > 0.05:
        return "gu"
    if devanagari_chars / total > 0.05:
        return "hi"
    return "en"


def _sanitize(text: str, max_length: int = 2000) -> str:
    """Strip HTML tags, null bytes, excessive whitespace; truncate."""
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("\x00", "")
    text = re.sub(r"\s+", " ", text).strip()
    return text[:max_length]


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class VoiceTriageAgent:
    """
    Agent 1: Converts raw patient description into structured TriageInput.
    """

    def process(
        self,
        raw_input: str,
        language: str = "auto",
        patient_id: Optional[int] = None,
    ) -> TriageInput:
        """
        Main entry point.

        Parameters
        ----------
        raw_input  : Free-form patient symptom description (text or voice transcript).
        language   : Language code ("en" / "gu" / "hi" / "auto").
        patient_id : Optional patient ID for logging context.

        Returns
        -------
        Validated TriageInput instance.
        """
        logger.info(
            "[VoiceTriageAgent] Processing input patient_id=%s lang=%s len=%d",
            patient_id,
            language,
            len(raw_input),
        )

        # 1. Sanitize
        clean_input = _sanitize(raw_input)

        # 2. Detect language
        if language in ("auto", "", None):
            language = _detect_language(clean_input)
            logger.debug("[VoiceTriageAgent] Detected language: %s", language)

        # 3. Pre-process: Gujarati/Hindi keyword mapping
        pre_symptoms = _apply_gujarati_mapping(clean_input)
        logger.debug("[VoiceTriageAgent] Pre-mapped symptoms: %s", pre_symptoms)

        # 4. Call Granite for deeper extraction
        try:
            granite_result = granite_service.extract_symptoms(clean_input, language)
            ai_symptoms: List[str] = granite_result.get("symptoms", [])
            duration: str = granite_result.get("duration", "not specified")
            additional_info: List[str] = granite_result.get("additional_info", [])
            normalized_text: str = granite_result.get("normalized_text", clean_input)
        except Exception as exc:
            logger.warning("[VoiceTriageAgent] Granite extraction failed (%s) – using pre-map only", exc)
            ai_symptoms = []
            duration = "not specified"
            additional_info = []
            normalized_text = clean_input

        # 5. Merge: AI results take precedence; pre-mapped symptoms fill gaps
        merged_symptoms = list(ai_symptoms)  # copy
        ai_lower = {s.lower() for s in ai_symptoms}
        for s in pre_symptoms:
            if s.lower() not in ai_lower:
                merged_symptoms.append(s)

        # Ensure we have at least something
        if not merged_symptoms:
            merged_symptoms = ["general discomfort"]

        # 6. Build and validate TriageInput
        triage_input = TriageInput(
            symptoms=merged_symptoms,
            duration=duration or "not specified",
            language=language,
            additional_info=additional_info,
            normalized_text=normalized_text or clean_input,
            raw_input=raw_input,
        )

        logger.info(
            "[VoiceTriageAgent] Result: symptoms=%s duration=%s",
            triage_input.symptoms,
            triage_input.duration,
        )
        return triage_input
