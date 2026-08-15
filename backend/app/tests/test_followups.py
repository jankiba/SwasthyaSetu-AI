"""
Tests for follow-up endpoints.

Covers:
  GET   /api/followups              – list follow-ups (auth required)
  POST  /api/followups              – create a follow-up
  PATCH /api/followups/{id}         – update follow-up status / fields

Seeded data contains 10 follow-ups across three ASHA workers.
The ASHA worker has asha_worker.id = 1, patient.id = 1, and patient.id = 2
from the seed's first two FollowUp entries.
"""

import pytest
from datetime import date, timedelta


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _future_date(days: int = 7) -> str:
    return (date.today() + timedelta(days=days)).strftime("%Y-%m-%d")


class TestListFollowUps:
    def test_list_followups_returns_list(self, client, asha_token):
        """GET /api/followups returns a list."""
        resp = client.get("/api/followups", headers=_auth(asha_token))
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_list_followups_seeded_data_present(self, client, asha_token):
        """At least the 10 seeded follow-ups appear in the response."""
        resp = client.get("/api/followups", headers=_auth(asha_token))
        assert resp.status_code == 200
        assert len(resp.json()) >= 10

    def test_followup_record_has_correct_shape(self, client, asha_token):
        """Each follow-up has the required fields."""
        resp = client.get("/api/followups", headers=_auth(asha_token))
        assert resp.status_code == 200
        record = resp.json()[0]
        for field in ("id", "patient_id", "assigned_asha_id",
                      "scheduled_date", "priority", "status", "created_at"):
            assert field in record, f"Missing field: {field}"

    def test_filter_by_status_pending(self, client, asha_token):
        """Filtering by status=PENDING returns only PENDING follow-ups."""
        resp = client.get("/api/followups?status=PENDING", headers=_auth(asha_token))
        assert resp.status_code == 200
        results = resp.json()
        for fu in results:
            assert fu["status"] == "PENDING"

    def test_filter_by_patient_id(self, client, asha_token):
        """Filtering by patient_id returns only that patient's follow-ups."""
        resp = client.get("/api/followups?patient_id=1", headers=_auth(asha_token))
        assert resp.status_code == 200
        results = resp.json()
        for fu in results:
            assert fu["patient_id"] == 1

    def test_list_followups_requires_auth(self, client):
        """GET /api/followups returns 401 without authentication."""
        resp = client.get("/api/followups")
        assert resp.status_code == 401


class TestCreateFollowUp:
    def test_create_followup_returns_201(self, client, asha_token):
        """POST /api/followups creates a follow-up and returns 201."""
        resp = client.post(
            "/api/followups",
            json={
                "patient_id": 1,
                "assigned_asha_id": 1,
                "reason": "Test follow-up from automated test",
                "scheduled_date": _future_date(10),
                "priority": "MEDIUM",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201

    def test_create_followup_response_shape(self, client, asha_token):
        """Created follow-up has all required fields in the response."""
        resp = client.post(
            "/api/followups",
            json={
                "patient_id": 2,
                "assigned_asha_id": 1,
                "reason": "Post-discharge check",
                "scheduled_date": _future_date(12),
                "priority": "HIGH",
                "notes": "Verify medication adherence",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201
        body = resp.json()
        for field in ("id", "patient_id", "assigned_asha_id",
                      "scheduled_date", "priority", "status"):
            assert field in body, f"Missing field: {field}"

    def test_new_followup_status_is_pending(self, client, asha_token):
        """A freshly created follow-up has default status PENDING."""
        resp = client.post(
            "/api/followups",
            json={
                "patient_id": 3,
                "assigned_asha_id": 1,
                "reason": "Routine wellness check",
                "scheduled_date": _future_date(14),
                "priority": "LOW",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201
        assert resp.json()["status"] == "PENDING"

    def test_create_followup_with_triage_session(self, client, asha_token):
        """A follow-up can be linked to a triage session id."""
        resp = client.post(
            "/api/followups",
            json={
                "patient_id": 1,
                "triage_session_id": 1,
                "assigned_asha_id": 1,
                "reason": "Post-triage monitoring",
                "scheduled_date": _future_date(3),
                "priority": "MEDIUM",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201
        assert resp.json()["triage_session_id"] == 1

    def test_create_followup_urgent_priority(self, client, asha_token):
        """URGENT priority is accepted and persisted correctly."""
        resp = client.post(
            "/api/followups",
            json={
                "patient_id": 2,
                "assigned_asha_id": 1,
                "reason": "Emergency post-event follow-up",
                "scheduled_date": _future_date(1),
                "priority": "URGENT",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201
        assert resp.json()["priority"] == "URGENT"

    def test_create_followup_requires_auth(self, client):
        """POST /api/followups returns 401 without authentication."""
        resp = client.post(
            "/api/followups",
            json={
                "patient_id": 1,
                "assigned_asha_id": 1,
                "reason": "Test",
                "scheduled_date": _future_date(5),
                "priority": "MEDIUM",
            },
        )
        assert resp.status_code == 401


class TestUpdateFollowUp:
    def _create_followup(self, client, asha_token) -> int:
        """Helper: create a follow-up and return its id."""
        resp = client.post(
            "/api/followups",
            json={
                "patient_id": 4,
                "assigned_asha_id": 1,
                "reason": "Update test follow-up",
                "scheduled_date": _future_date(6),
                "priority": "MEDIUM",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201
        return resp.json()["id"]

    def test_patch_status_to_completed(self, client, asha_token):
        """PATCH /api/followups/{id} updates status to COMPLETED."""
        fu_id = self._create_followup(client, asha_token)
        patch_resp = client.patch(
            f"/api/followups/{fu_id}",
            json={"status": "COMPLETED"},
            headers=_auth(asha_token),
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["status"] == "COMPLETED"

    def test_patch_status_to_missed(self, client, asha_token):
        """Follow-up can be marked as MISSED."""
        fu_id = self._create_followup(client, asha_token)
        patch_resp = client.patch(
            f"/api/followups/{fu_id}",
            json={"status": "MISSED"},
            headers=_auth(asha_token),
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["status"] == "MISSED"

    def test_patch_notes_updates_correctly(self, client, asha_token):
        """PATCH updates notes field."""
        fu_id = self._create_followup(client, asha_token)
        new_notes = "Patient visited and medications checked."
        patch_resp = client.patch(
            f"/api/followups/{fu_id}",
            json={"notes": new_notes},
            headers=_auth(asha_token),
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["notes"] == new_notes

    def test_patch_reschedule_updates_date(self, client, asha_token):
        """PATCH can reschedule a follow-up to a new date."""
        fu_id = self._create_followup(client, asha_token)
        new_date = _future_date(30)
        patch_resp = client.patch(
            f"/api/followups/{fu_id}",
            json={"status": "RESCHEDULED", "scheduled_date": new_date},
            headers=_auth(asha_token),
        )
        assert patch_resp.status_code == 200
        body = patch_resp.json()
        assert body["status"] == "RESCHEDULED"
        assert body["scheduled_date"] == new_date

    def test_patch_nonexistent_followup_returns_404(self, client, asha_token):
        """PATCH on a non-existent follow-up returns 404."""
        resp = client.patch(
            "/api/followups/999999",
            json={"status": "COMPLETED"},
            headers=_auth(asha_token),
        )
        assert resp.status_code == 404

    def test_patch_followup_requires_auth(self, client, asha_token):
        """PATCH /api/followups/{id} returns 401 without authentication."""
        fu_id = self._create_followup(client, asha_token)
        resp = client.patch(
            f"/api/followups/{fu_id}",
            json={"status": "COMPLETED"},
        )
        assert resp.status_code == 401
