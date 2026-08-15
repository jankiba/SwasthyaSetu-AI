"""
IBM Granite LLM service for SwasthyaSetu AI.

Production path  : IBM watsonx.ai REST API with IAM token caching.
Development path : Deterministic mock responses (DEVELOPMENT_MODE=true or missing credentials).

All public methods are safe to call without try/except at the call-site; any
internal error falls back to the rule-based mock and logs a warning.
"""

import json
import logging
import re
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Type

import requests
from pydantic import BaseModel, ValidationError

from app.config.settings import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Internal Pydantic validation schemas for Granite JSON responses
# ---------------------------------------------------------------------------

class _SymptomExtractionSchema(BaseModel):
    symptoms: List[str]
    duration: str
    language: str
    additional_info: List[str]
    normalized_text: str


class _SeverityClassificationSchema(BaseModel):
    severity: str          # GREEN | YELLOW | ORANGE | RED
    severity_score: int    # 1-10
    reasoning_summary: str
    recommended_action: str
    requires_doctor: bool
    requires_emergency: bool


# ---------------------------------------------------------------------------
# Helper: sanitize user input to prevent prompt injection
# ---------------------------------------------------------------------------

def _sanitize_input(text: str, max_length: int = 2000) -> str:
    """Strip HTML tags, null bytes, and limit length."""
    text = re.sub(r"<[^>]+>", "", text)          # strip HTML
    text = text.replace("\x00", "")               # null bytes
    text = text.strip()[:max_length]
    return text


# ---------------------------------------------------------------------------
# GraniteService
# ---------------------------------------------------------------------------

class GraniteService:
    """Centralised IBM Granite / watsonx.ai service."""

    # IAM token cache
    _iam_token: Optional[str] = None
    _iam_token_expiry: float = 0.0

    def __init__(self):
        self._use_mock = (
            settings.DEVELOPMENT_MODE
            or not settings.IBM_API_KEY
            or not settings.IBM_PROJECT_ID
        )
        if self._use_mock:
            logger.warning(
                "[GraniteService] Running in MOCK mode – no real IBM API calls will be made."
            )
        else:
            logger.info(
                "[GraniteService] Production mode – IBM watsonx.ai region=%s model=%s",
                settings.IBM_REGION,
                settings.IBM_GRANITE_MODEL_ID,
            )

    # ------------------------------------------------------------------
    # IAM token management
    # ------------------------------------------------------------------

    def _get_iam_token(self) -> str:
        """Return a valid IAM bearer token, refreshing if needed."""
        if self._iam_token and time.time() < self._iam_token_expiry - 60:
            return self._iam_token

        logger.debug("[GraniteService] Refreshing IAM token …")
        resp = requests.post(
            "https://iam.cloud.ibm.com/identity/token",
            data={
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey": settings.IBM_API_KEY,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        GraniteService._iam_token = data["access_token"]
        GraniteService._iam_token_expiry = time.time() + data.get("expires_in", 3600)
        return GraniteService._iam_token

    # ------------------------------------------------------------------
    # Core generation
    # ------------------------------------------------------------------

    def generate_text(
        self,
        prompt: str,
        max_tokens: int = 512,
        temperature: float = 0.2,
        stop_sequences: Optional[List[str]] = None,
    ) -> str:
        """
        Call IBM watsonx.ai text generation endpoint and return raw text.
        Falls back to empty string on error (callers handle fallback logic).
        """
        if self._use_mock:
            return ""  # callers detect empty string and use mock branch

        url = (
            f"https://{settings.IBM_REGION}.ml.cloud.ibm.com"
            "/ml/v1/text/generation?version=2023-05-29"
        )
        headers = {
            "Authorization": f"Bearer {self._get_iam_token()}",
            "Content-Type": "application/json",
        }
        payload: Dict[str, Any] = {
            "model_id": settings.IBM_GRANITE_MODEL_ID,
            "project_id": settings.IBM_PROJECT_ID,
            "input": prompt,
            "parameters": {
                "max_new_tokens": max_tokens,
                "temperature": temperature,
                "decoding_method": "greedy" if temperature == 0 else "sample",
            },
        }
        if stop_sequences:
            payload["parameters"]["stop_sequences"] = stop_sequences

        ts = datetime.utcnow().isoformat()
        logger.info("[GraniteService %s] POST %s tokens=%d temp=%.2f", ts, url, max_tokens, temperature)

        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        result = resp.json()
        generated = result["results"][0]["generated_text"]
        logger.debug("[GraniteService %s] Response: %s", ts, generated[:200])
        return generated

    def validate_json_response(self, response: str, schema_class: Type[BaseModel]) -> dict:
        """
        Extract the first JSON object from *response* and validate against *schema_class*.
        Returns the validated dict on success, raises ValueError on failure.
        """
        match = re.search(r"\{.*\}", response, re.DOTALL)
        if not match:
            raise ValueError(f"No JSON object found in response: {response[:200]!r}")
        try:
            raw = json.loads(match.group())
            validated = schema_class(**raw)
            return validated.model_dump()
        except (json.JSONDecodeError, ValidationError) as exc:
            raise ValueError(f"JSON validation failed: {exc}") from exc

    # ------------------------------------------------------------------
    # Task-specific methods
    # ------------------------------------------------------------------

    def extract_symptoms(self, raw_input: str, language: str = "en") -> dict:
        """
        Extract structured symptoms from free-form patient input.
        Returns a dict matching _SymptomExtractionSchema.
        """
        raw_input = _sanitize_input(raw_input)
        ts = datetime.utcnow().isoformat()
        logger.info("[GraniteService %s] extract_symptoms lang=%s input_len=%d", ts, language, len(raw_input))

        if not self._use_mock:
            prompt = (
                "You are a medical AI assistant specialised in rural Indian healthcare.\n"
                "Extract structured symptom information from the patient's description.\n\n"
                f"Patient input (language: {language}):\n{raw_input}\n\n"
                "Respond ONLY with a JSON object in this exact format:\n"
                "{\n"
                '  "symptoms": ["<symptom1>", "<symptom2>"],\n'
                '  "duration": "<how long symptoms have been present>",\n'
                f'  "language": "{language}",\n'
                '  "additional_info": ["<any extra details like severity, triggers>"],\n'
                '  "normalized_text": "<clean English summary of the complaint>"\n'
                "}\n"
                "Do not include any text outside the JSON object."
            )
            try:
                raw_response = self.generate_text(prompt, max_tokens=300, temperature=0.1)
                return self.validate_json_response(raw_response, _SymptomExtractionSchema)
            except Exception as exc:
                logger.warning("[GraniteService] extract_symptoms failed (%s), retrying with stricter prompt", exc)
                try:
                    strict_prompt = prompt + "\nRemember: output ONLY valid JSON, nothing else."
                    raw_response = self.generate_text(strict_prompt, max_tokens=300, temperature=0.0)
                    return self.validate_json_response(raw_response, _SymptomExtractionSchema)
                except Exception as exc2:
                    logger.error("[GraniteService] extract_symptoms retry failed (%s), using rule-based fallback", exc2)

        # Mock / fallback
        return self._mock_extract_symptoms(raw_input, language)

    def classify_severity(
        self,
        symptoms: List[str],
        duration: str,
        additional_info: List[str],
    ) -> dict:
        """
        Advisory severity classification via Granite.
        NOTE: SeverityAgent MUST apply deterministic red-flag rules FIRST.
        Returns a dict matching _SeverityClassificationSchema.
        """
        ts = datetime.utcnow().isoformat()
        logger.info("[GraniteService %s] classify_severity symptoms=%s", ts, symptoms)

        if not self._use_mock:
            prompt = (
                "You are a medical triage AI for rural India. Classify the severity of the patient's symptoms.\n\n"
                f"Symptoms: {', '.join(symptoms)}\n"
                f"Duration: {duration}\n"
                f"Additional info: {', '.join(additional_info) if additional_info else 'None'}\n\n"
                "Severity levels:\n"
                "  GREEN  – Mild, home management appropriate\n"
                "  YELLOW – Moderate, doctor visit within 24 hours\n"
                "  ORANGE – High, same-day doctor visit required\n"
                "  RED    – Emergency, immediate hospital care\n\n"
                "Respond ONLY with a JSON object:\n"
                "{\n"
                '  "severity": "GREEN|YELLOW|ORANGE|RED",\n'
                '  "severity_score": <1-10>,\n'
                '  "reasoning_summary": "<brief clinical reasoning>",\n'
                '  "recommended_action": "<specific next step for patient>",\n'
                '  "requires_doctor": true|false,\n'
                '  "requires_emergency": true|false\n'
                "}"
            )
            try:
                raw_response = self.generate_text(prompt, max_tokens=256, temperature=0.1)
                return self.validate_json_response(raw_response, _SeverityClassificationSchema)
            except Exception as exc:
                logger.warning("[GraniteService] classify_severity failed (%s), retrying", exc)
                try:
                    raw_response = self.generate_text(
                        prompt + "\nOutput ONLY the JSON object.",
                        max_tokens=256,
                        temperature=0.0,
                    )
                    return self.validate_json_response(raw_response, _SeverityClassificationSchema)
                except Exception as exc2:
                    logger.error("[GraniteService] classify_severity retry failed (%s), using fallback", exc2)

        return self._mock_classify_severity(symptoms, duration)

    def generate_patient_explanation(self, triage_result: dict, language: str = "en") -> str:
        """
        Generate a simple, patient-friendly explanation of the triage result.
        For Gujarati (gu): returns English text with Gujarati-script key phrases.
        """
        ts = datetime.utcnow().isoformat()
        logger.info("[GraniteService %s] generate_patient_explanation lang=%s severity=%s",
                    ts, language, triage_result.get("severity"))

        if not self._use_mock:
            severity = triage_result.get("severity", "GREEN")
            symptoms = triage_result.get("extracted_symptoms", [])
            action = triage_result.get("recommended_action", "")
            lang_instruction = (
                "Respond in English but include key phrases in Gujarati script in parentheses."
                if language == "gu"
                else "Respond in simple English."
            )
            prompt = (
                f"You are a compassionate health assistant. {lang_instruction}\n"
                "Explain the following triage result to the patient in 3-4 simple sentences:\n\n"
                f"Severity: {severity}\n"
                f"Symptoms detected: {', '.join(symptoms) if symptoms else 'Not specified'}\n"
                f"Recommended action: {action}\n\n"
                "Be reassuring, clear, and avoid medical jargon. "
                "Always end with: 'This is a preliminary assessment only and does not replace a qualified doctor.'"
            )
            try:
                text = self.generate_text(prompt, max_tokens=200, temperature=0.3)
                if text.strip():
                    return text.strip()
            except Exception as exc:
                logger.warning("[GraniteService] generate_patient_explanation failed (%s)", exc)

        return self._mock_patient_explanation(triage_result, language)

    def summarize_patient_history(self, patient_data: dict, triage_history: list) -> str:
        """
        Generate a concise patient history summary for ASHA workers.
        """
        ts = datetime.utcnow().isoformat()
        logger.info("[GraniteService %s] summarize_patient_history patient_id=%s sessions=%d",
                    ts, patient_data.get("id"), len(triage_history))

        if not self._use_mock:
            history_text = "\n".join(
                f"- {t.get('created_at', '')}: {t.get('severity')} – {', '.join(t.get('extracted_symptoms', []))}"
                for t in triage_history[-5:]  # last 5 sessions
            )
            prompt = (
                "You are a rural healthcare coordinator. Summarize the following patient history for an ASHA worker.\n\n"
                f"Patient: {patient_data.get('name')}, Age: {patient_data.get('age')}, "
                f"Sex: {patient_data.get('sex')}\n"
                f"Known conditions: {patient_data.get('known_conditions', 'None')}\n"
                f"Village: {patient_data.get('village', 'N/A')}\n\n"
                f"Recent triage history:\n{history_text or 'No history'}\n\n"
                "Write a concise 4-5 sentence summary highlighting key health concerns, patterns, "
                "and recommended monitoring actions."
            )
            try:
                text = self.generate_text(prompt, max_tokens=300, temperature=0.2)
                if text.strip():
                    return text.strip()
            except Exception as exc:
                logger.warning("[GraniteService] summarize_patient_history failed (%s)", exc)

        name = patient_data.get("name", "Patient")
        age = patient_data.get("age", "?")
        sessions = len(triage_history)
        mock_text = (
            f"[MOCK] {name} (age {age}) has had {sessions} triage session(s) recorded in the system. "
            "Review the triage history for any recurring symptoms or escalating severity. "
            "Ensure scheduled follow-ups are completed and medications are taken as directed. "
            "Consult the PHC doctor if symptoms persist or worsen."
        )
        return mock_text

    def generate_followup_summary(self, followup: dict, patient: dict) -> str:
        """
        Generate a natural-language summary of what to check during a follow-up visit.
        """
        ts = datetime.utcnow().isoformat()
        logger.info("[GraniteService %s] generate_followup_summary followup_id=%s", ts, followup.get("id"))

        if not self._use_mock:
            prompt = (
                "You are an ASHA worker coordinator. Generate a brief follow-up visit checklist.\n\n"
                f"Patient: {patient.get('name')}, Age: {patient.get('age')}\n"
                f"Follow-up reason: {followup.get('reason', 'Post-triage monitoring')}\n"
                f"Scheduled date: {followup.get('scheduled_date')}\n"
                f"Priority: {followup.get('priority')}\n\n"
                "List 3-5 specific things the ASHA worker should check or ask the patient. "
                "Be concise and practical."
            )
            try:
                text = self.generate_text(prompt, max_tokens=200, temperature=0.2)
                if text.strip():
                    return text.strip()
            except Exception as exc:
                logger.warning("[GraniteService] generate_followup_summary failed (%s)", exc)

        reason = followup.get("reason", "post-triage monitoring")
        patient_name = patient.get("name", "the patient")
        mock_text = (
            f"[MOCK] Follow-up checklist for {patient_name}: "
            f"1) Check if symptoms related to '{reason}' have resolved or worsened. "
            "2) Verify medication compliance. "
            "3) Measure temperature and record vitals if possible. "
            "4) Ask about new symptoms. "
            "5) Confirm next appointment or refer to PHC if symptoms persist."
        )
        return mock_text

    def assess_medicine_needs(self, stock_data: list) -> dict:
        """
        Analyse medicine stock data and return priority restocking recommendations.
        """
        ts = datetime.utcnow().isoformat()
        logger.info("[GraniteService %s] assess_medicine_needs items=%d", ts, len(stock_data))

        critical = [s for s in stock_data if s.get("stock_status") == "OUT_OF_STOCK"]
        low = [s for s in stock_data if s.get("stock_status") == "LOW_STOCK"]

        if not self._use_mock:
            stock_text = "\n".join(
                f"- {s.get('medicine_name', 'Unknown')}: {s.get('available_quantity', 0)} "
                f"units (threshold: {s.get('minimum_threshold', 20)}, status: {s.get('stock_status')})"
                for s in stock_data
            )
            prompt = (
                "You are a PHC pharmacy coordinator in rural India. "
                "Analyze the following medicine stock situation and provide recommendations.\n\n"
                f"Stock data:\n{stock_text or 'No stock data'}\n\n"
                "Provide:\n"
                "1. A brief overall assessment (2 sentences)\n"
                "2. Top priority medicines to restock (list)\n"
                "3. Any seasonal or disease-pattern observations\n"
                "Be concise and actionable."
            )
            try:
                text = self.generate_text(prompt, max_tokens=300, temperature=0.2)
                if text.strip():
                    return {
                        "analysis": text.strip(),
                        "priority_medicines": [s.get("medicine_name") for s in critical + low[:3]],
                        "critical_count": len(critical),
                        "low_count": len(low),
                        "mock_response": False,
                    }
            except Exception as exc:
                logger.warning("[GraniteService] assess_medicine_needs failed (%s)", exc)

        analysis = (
            f"[MOCK] {len(critical)} medicine(s) are completely out of stock and require immediate procurement. "
            f"{len(low)} medicine(s) are running low and should be restocked within the week. "
            "Prioritise essential medicines such as ORS, paracetamol, and antibiotics. "
            "Contact the district health office for emergency procurement if needed."
        )
        return {
            "analysis": analysis,
            "priority_medicines": [s.get("medicine_name", "Unknown") for s in (critical + low)[:5]],
            "critical_count": len(critical),
            "low_count": len(low),
            "mock_response": True,
        }

    # ------------------------------------------------------------------
    # Mock helpers
    # ------------------------------------------------------------------

    def _mock_extract_symptoms(self, raw_input: str, language: str) -> dict:
        text_lower = raw_input.lower()
        symptoms = []
        if any(w in text_lower for w in ["fever", "taav", "tav", "bukhar"]):
            symptoms.append("fever")
        if any(w in text_lower for w in ["headache", "mathu dukhe", "sir dard"]):
            symptoms.append("headache")
        if any(w in text_lower for w in ["cough", "khasi", "khansi"]):
            symptoms.append("cough")
        if any(w in text_lower for w in ["vomit", "ulsas", "ulti"]):
            symptoms.append("vomiting")
        if any(w in text_lower for w in ["stomach", "pet dard", "abdomen"]):
            symptoms.append("stomach pain")
        if any(w in text_lower for w in ["breathing", "sans", "breathe", "breath"]):
            symptoms.append("breathing difficulty")
        if any(w in text_lower for w in ["chest", "chhati"]):
            symptoms.append("chest pain")
        if any(w in text_lower for w in ["unconscious", "behosh"]):
            symptoms.append("unconscious")
        if not symptoms:
            symptoms = ["general discomfort"]

        return {
            "symptoms": symptoms,
            "duration": "not specified",
            "language": language,
            "additional_info": [],
            "normalized_text": f"Patient reports: {', '.join(symptoms)}",
            "mock_response": True,
        }

    def _mock_classify_severity(self, symptoms: List[str], duration: str) -> dict:
        emergency_symptoms = {
            "chest pain", "breathing difficulty", "unconscious",
            "severe bleeding", "seizure", "convulsions",
        }
        high_symptoms = {
            "high fever", "vomiting blood", "blood in stool", "severe headache",
        }
        s_set = {s.lower() for s in symptoms}

        if s_set & emergency_symptoms:
            return {
                "severity": "RED",
                "severity_score": 9,
                "reasoning_summary": "Emergency symptom detected in mock classification.",
                "recommended_action": "Call 108 immediately. Rush to nearest emergency facility.",
                "requires_doctor": True,
                "requires_emergency": True,
                "mock_response": True,
            }
        if s_set & high_symptoms:
            return {
                "severity": "ORANGE",
                "severity_score": 7,
                "reasoning_summary": "High-severity symptoms detected.",
                "recommended_action": "Visit PHC or doctor today. Do not delay.",
                "requires_doctor": True,
                "requires_emergency": False,
                "mock_response": True,
            }
        if symptoms and symptoms != ["general discomfort"]:
            return {
                "severity": "YELLOW",
                "severity_score": 4,
                "reasoning_summary": "Moderate symptoms detected. Monitor closely.",
                "recommended_action": "Visit PHC within 24 hours. Rest and stay hydrated.",
                "requires_doctor": True,
                "requires_emergency": False,
                "mock_response": True,
            }
        return {
            "severity": "GREEN",
            "severity_score": 2,
            "reasoning_summary": "No critical symptoms detected.",
            "recommended_action": "Monitor at home. Maintain rest and hydration.",
            "requires_doctor": False,
            "requires_emergency": False,
            "mock_response": True,
        }

    def _mock_patient_explanation(self, triage_result: dict, language: str) -> str:
        severity = triage_result.get("severity", "GREEN")
        action = triage_result.get("recommended_action", "Please follow up with your local health worker.")
        base = {
            "GREEN": "Your symptoms appear mild at this time. Please rest, drink plenty of fluids, and monitor your condition.",
            "YELLOW": "You have moderate symptoms that need attention. Please visit your nearest PHC within the next 24 hours.",
            "ORANGE": "Your symptoms are concerning. Please visit a doctor today without delay.",
            "RED": "This is a medical emergency (આ એક તબીબી કટોકટી છે). Call 108 or go to the nearest hospital immediately.",
        }.get(severity, "Please consult your ASHA worker or PHC.")

        explanation = f"[MOCK] {base} {action} "
        if language == "gu":
            explanation += "(આ એક પ્રારંભિક મૂલ્યાંકન છે.) "
        explanation += "This is a preliminary assessment only and does not replace a qualified doctor."
        return explanation


# Module-level singleton
granite_service = GraniteService()
