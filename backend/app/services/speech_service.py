"""
Speech-to-text abstraction for SwasthyaSetu AI.

Provides a unified interface for converting audio input to text.
Supports two backends:
  - Production : IBM Watson Speech to Text (when credentials are present)
  - Development: Returns the raw bytes decoded as UTF-8 (mock / passthrough)

Usage
-----
    from app.services.speech_service import speech_service
    text = speech_service.transcribe(audio_bytes, language="gu-IN")
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Language code mapping from our internal codes to Watson STT codes
_LANGUAGE_MAP = {
    "en": "en-IN",    # English (India)
    "gu": "gu-IN",    # Gujarati (India)
    "hi": "hi-IN",    # Hindi (India)
}


class SpeechService:
    """
    Speech-to-text abstraction with IBM Watson STT as the production backend.
    Falls back to passthrough mock when credentials are absent.
    """

    def __init__(self):
        self._watson_available = self._init_watson()

    def _init_watson(self) -> bool:
        """
        Attempt to import and initialise the IBM Watson STT client.
        Returns True if the client is ready, False otherwise.
        """
        try:
            from app.config.settings import settings  # local import to avoid circular
            watson_api_key = getattr(settings, "IBM_WATSON_STT_API_KEY", "")
            watson_url = getattr(settings, "IBM_WATSON_STT_URL", "")

            if not watson_api_key or not watson_url:
                logger.info(
                    "[SpeechService] IBM Watson STT credentials not configured – running in mock mode."
                )
                return False

            from ibm_watson import SpeechToTextV1  # type: ignore[import]
            from ibm_cloud_sdk_core.authenticators import IAMAuthenticator  # type: ignore[import]

            authenticator = IAMAuthenticator(watson_api_key)
            self._stt_client = SpeechToTextV1(authenticator=authenticator)
            self._stt_client.set_service_url(watson_url)
            logger.info("[SpeechService] IBM Watson STT initialised successfully.")
            return True

        except Exception as exc:
            logger.warning("[SpeechService] Could not initialise Watson STT: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def transcribe(
        self,
        audio_bytes: bytes,
        language: str = "en",
        content_type: str = "audio/wav",
    ) -> str:
        """
        Transcribe *audio_bytes* to text.

        Parameters
        ----------
        audio_bytes  : Raw audio file content.
        language     : Internal language code ("en" / "gu" / "hi").
        content_type : MIME type of the audio (default: audio/wav).

        Returns
        -------
        Transcribed text string, or an empty string on failure.
        """
        watson_lang = _LANGUAGE_MAP.get(language, "en-IN")

        if self._watson_available:
            return self._transcribe_watson(audio_bytes, watson_lang, content_type)

        return self._mock_transcribe(audio_bytes, language)

    def transcribe_base64(
        self,
        audio_b64: str,
        language: str = "en",
        content_type: str = "audio/wav",
    ) -> str:
        """
        Convenience wrapper: accepts a base64-encoded audio string.
        """
        import base64
        audio_bytes = base64.b64decode(audio_b64)
        return self.transcribe(audio_bytes, language, content_type)

    def get_supported_languages(self) -> list:
        """Return list of supported language codes."""
        return list(_LANGUAGE_MAP.keys())

    # ------------------------------------------------------------------
    # Backends
    # ------------------------------------------------------------------

    def _transcribe_watson(
        self,
        audio_bytes: bytes,
        watson_language: str,
        content_type: str,
    ) -> str:
        """Transcribe using IBM Watson Speech to Text."""
        import io

        try:
            response = self._stt_client.recognize(
                audio=io.BytesIO(audio_bytes),
                content_type=content_type,
                model=f"{watson_language}_BroadbandModel",
                smart_formatting=True,
                profanity_filter=False,
            ).get_result()

            results = response.get("results", [])
            if not results:
                logger.warning("[SpeechService] Watson returned no transcription results.")
                return ""

            transcript = " ".join(
                r["alternatives"][0]["transcript"]
                for r in results
                if r.get("alternatives")
            )
            logger.info("[SpeechService] Watson transcribed %d chars.", len(transcript))
            return transcript.strip()

        except Exception as exc:
            logger.error("[SpeechService] Watson transcription error: %s", exc)
            return ""

    def _mock_transcribe(self, audio_bytes: bytes, language: str) -> str:
        """
        Mock transcription: attempt to decode bytes as UTF-8 text.
        This handles the common dev-mode case where the caller passes a
        text string encoded as bytes rather than real audio.
        """
        try:
            text = audio_bytes.decode("utf-8").strip()
            logger.info(
                "[SpeechService] MOCK transcription – returning decoded text (%d chars).", len(text)
            )
            return text
        except UnicodeDecodeError:
            logger.warning("[SpeechService] MOCK mode: audio bytes are not valid UTF-8 text.")
            return "[Audio transcription not available in development mode]"


# Module-level singleton
speech_service = SpeechService()
