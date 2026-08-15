"""
Tests for SeverityAgent directly (unit tests, no HTTP layer).

These tests instantiate SeverityAgent directly and verify the deterministic
red-flag safety rules.  They work WITHOUT IBM credentials because:
  - DEVELOPMENT_MODE=True by default in settings.py
  - Red-flag detection is entirely deterministic (no AI call)
  - The mock path of GraniteService is used for non-red-flag cases
"""

import pytest

from app.agents.severity_agent import SeverityAgent
from app.agents.voice_triage_agent import TriageInput


def _make_input(symptoms: list, duration: str = "unknown") -> TriageInput:
    """Helper to build a TriageInput with the given symptom list."""
    return TriageInput(
        symptoms=symptoms,
        duration=duration,
        language="en",
        additional_info=[],
        normalized_text=" ".join(symptoms),
        raw_input=" ".join(symptoms),
    )


@pytest.fixture(scope="module")
def agent() -> SeverityAgent:
    return SeverityAgent()


class TestRedFlagDetection:
    """Each deterministic red-flag symptom must force RED severity."""

    def test_chest_pain_is_red(self, agent):
        result = agent.classify(_make_input(["chest pain"]))
        assert result.severity == "RED"
        assert result.red_flag_triggered is True

    def test_difficulty_breathing_is_red(self, agent):
        result = agent.classify(_make_input(["difficulty breathing"]))
        assert result.severity == "RED"
        assert result.red_flag_triggered is True

    def test_unconscious_is_red(self, agent):
        result = agent.classify(_make_input(["unconscious"]))
        assert result.severity == "RED"
        assert result.red_flag_triggered is True

    def test_seizure_is_red(self, agent):
        result = agent.classify(_make_input(["seizure"]))
        assert result.severity == "RED"
        assert result.red_flag_triggered is True

    def test_snake_bite_is_red(self, agent):
        result = agent.classify(_make_input(["snake bite"]))
        assert result.severity == "RED"
        assert result.red_flag_triggered is True


class TestNonRedFlagCases:
    def test_simple_fever_is_not_red(self, agent):
        """Fever alone should not trigger RED; GREEN or YELLOW is expected."""
        result = agent.classify(_make_input(["fever"]))
        assert result.severity in ("GREEN", "YELLOW")
        assert result.red_flag_triggered is False

    def test_mild_cough_is_not_red(self, agent):
        """Mild cough without red-flag keywords stays below RED."""
        result = agent.classify(_make_input(["cough"]))
        assert result.severity != "RED"


class TestCaseInsensitivity:
    def test_chest_pain_uppercase_is_red(self, agent):
        """Red-flag detection is case-insensitive (CHEST PAIN → RED)."""
        result = agent.classify(_make_input(["CHEST PAIN"]))
        assert result.severity == "RED"

    def test_difficulty_breathing_mixed_case_is_red(self, agent):
        """Mixed-case red-flag phrase is still detected."""
        result = agent.classify(_make_input(["Difficulty Breathing"]))
        assert result.severity == "RED"

    def test_seizure_uppercase_is_red(self, agent):
        result = agent.classify(_make_input(["SEIZURE"]))
        assert result.severity == "RED"

    def test_unconscious_titlecase_is_red(self, agent):
        result = agent.classify(_make_input(["Unconscious"]))
        assert result.severity == "RED"


class TestSeverityScore:
    def test_red_flag_score_is_10(self, agent):
        """Deterministic red-flag cases always produce severity_score == 10."""
        result = agent.classify(_make_input(["chest pain"]))
        assert result.severity_score == 10

    def test_snake_bite_score_is_10(self, agent):
        result = agent.classify(_make_input(["snake bite"]))
        assert result.severity_score == 10

    def test_seizure_score_is_10(self, agent):
        result = agent.classify(_make_input(["seizure"]))
        assert result.severity_score == 10

    def test_all_red_flag_scores_are_gte_9(self, agent):
        """Every deterministic red-flag case must score >= 9."""
        red_flag_inputs = [
            ["chest pain"],
            ["difficulty breathing"],
            ["unconscious"],
            ["seizure"],
            ["snake bite"],
        ]
        for symptoms in red_flag_inputs:
            result = agent.classify(_make_input(symptoms))
            assert result.severity_score >= 9, (
                f"Expected score >= 9 for {symptoms}, got {result.severity_score}"
            )


class TestRequiresEmergency:
    def test_red_flag_requires_emergency_true(self, agent):
        """All deterministic red-flag triggers must set requires_emergency=True."""
        for symptoms in [
            ["chest pain"],
            ["difficulty breathing"],
            ["unconscious"],
            ["seizure"],
            ["snake bite"],
        ]:
            result = agent.classify(_make_input(symptoms))
            assert result.requires_emergency is True, (
                f"requires_emergency should be True for {symptoms}"
            )

    def test_simple_fever_does_not_require_emergency(self, agent):
        """Fever alone must not set requires_emergency=True."""
        result = agent.classify(_make_input(["fever"]))
        assert result.requires_emergency is False

    def test_red_flag_red_flag_symptom_is_populated(self, agent):
        """When a red flag fires, red_flag_symptom is set to the matched phrase."""
        result = agent.classify(_make_input(["chest pain"]))
        assert result.red_flag_symptom is not None
        assert "chest pain" in result.red_flag_symptom.lower()
