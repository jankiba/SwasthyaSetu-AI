"""
Tests for appointments and doctor endpoints.

Covers:
  GET  /api/doctors               – list all doctors
  GET  /api/doctors/{id}/availability – doctor availability schedule
  POST /api/appointments          – create appointment
  GET  /api/appointments          – list appointments
  PATCH /api/appointments/{id}/status – update appointment status
"""

import pytest
from datetime import date, timedelta


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _future_date(days: int = 5) -> str:
    """Return a date string DAYS from today in YYYY-MM-DD format."""
    return (date.today() + timedelta(days=days)).strftime("%Y-%m-%d")


class TestDoctors:
    def test_list_doctors_returns_at_least_one(self, client, asha_token):
        """GET /api/doctors returns a non-empty list."""
        resp = client.get("/api/doctors", headers=_auth(asha_token))
        assert resp.status_code == 200
        doctors = resp.json()
        assert isinstance(doctors, list)
        assert len(doctors) >= 1

    def test_list_doctors_has_correct_shape(self, client, asha_token):
        """Each doctor record contains id, name, and specialization."""
        resp = client.get("/api/doctors", headers=_auth(asha_token))
        assert resp.status_code == 200
        doctor = resp.json()[0]
        for field in ("id", "name", "specialization"):
            assert field in doctor, f"Missing field: {field}"

    def test_list_doctors_requires_auth(self, client):
        """GET /api/doctors returns 401 without auth."""
        resp = client.get("/api/doctors")
        assert resp.status_code == 401

    def test_get_doctor_by_id(self, client, asha_token):
        """GET /api/doctors/1 returns the first seeded doctor."""
        resp = client.get("/api/doctors/1", headers=_auth(asha_token))
        assert resp.status_code == 200
        body = resp.json()
        assert body["id"] == 1
        assert "name" in body

    def test_get_nonexistent_doctor_returns_404(self, client, asha_token):
        """GET /api/doctors/99999 returns 404."""
        resp = client.get("/api/doctors/99999", headers=_auth(asha_token))
        assert resp.status_code == 404


class TestDoctorAvailability:
    def test_doctor_availability_returns_data(self, client, asha_token):
        """GET /api/doctors/1/availability returns a list with availability records."""
        resp = client.get("/api/doctors/1/availability", headers=_auth(asha_token))
        assert resp.status_code == 200
        availability = resp.json()
        assert isinstance(availability, list)
        assert len(availability) >= 1

    def test_availability_has_correct_shape(self, client, asha_token):
        """Each availability record has day_of_week, start_time, end_time."""
        resp = client.get("/api/doctors/1/availability", headers=_auth(asha_token))
        assert resp.status_code == 200
        record = resp.json()[0]
        for field in ("id", "doctor_id", "day_of_week", "start_time", "end_time"):
            assert field in record, f"Missing field: {field}"

    def test_availability_requires_auth(self, client):
        """Availability endpoint requires authentication."""
        resp = client.get("/api/doctors/1/availability")
        assert resp.status_code == 401


class TestCreateAppointment:
    def test_create_appointment_returns_201(self, client, asha_token):
        """POST /api/appointments creates an appointment and returns 201."""
        resp = client.post(
            "/api/appointments",
            json={
                "patient_id": 1,
                "doctor_id": 1,
                "scheduled_date": _future_date(7),
                "scheduled_time": "10:00",
                "duration_minutes": 15,
                "consultation_type": "IN_PERSON",
                "notes": "Test appointment",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201

    def test_create_appointment_response_shape(self, client, asha_token):
        """Created appointment response contains all required fields."""
        resp = client.post(
            "/api/appointments",
            json={
                "patient_id": 1,
                "doctor_id": 2,
                "scheduled_date": _future_date(8),
                "scheduled_time": "11:00",
                "duration_minutes": 15,
                "consultation_type": "IN_PERSON",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201
        body = resp.json()
        for field in ("id", "patient_id", "doctor_id", "scheduled_date",
                      "scheduled_time", "status", "created_at"):
            assert field in body, f"Missing field: {field}"

    def test_new_appointment_status_is_scheduled(self, client, asha_token):
        """A freshly created appointment has status SCHEDULED."""
        resp = client.post(
            "/api/appointments",
            json={
                "patient_id": 1,
                "doctor_id": 3,
                "scheduled_date": _future_date(9),
                "scheduled_time": "09:30",
                "duration_minutes": 15,
                "consultation_type": "IN_PERSON",
            },
            headers=_auth(asha_token),
        )
        assert resp.status_code == 201
        assert resp.json()["status"] == "SCHEDULED"

    def test_create_appointment_requires_auth(self, client):
        """POST /api/appointments returns 401 without auth."""
        resp = client.post(
            "/api/appointments",
            json={
                "patient_id": 1,
                "doctor_id": 1,
                "scheduled_date": _future_date(10),
                "scheduled_time": "14:00",
                "duration_minutes": 15,
                "consultation_type": "IN_PERSON",
            },
        )
        assert resp.status_code == 401


class TestListAppointments:
    def test_list_appointments_returns_list(self, client, asha_token):
        """GET /api/appointments returns a list."""
        resp = client.get("/api/appointments", headers=_auth(asha_token))
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_list_appointments_seeded_data_present(self, client, asha_token):
        """At least the seeded appointments appear in the list."""
        resp = client.get("/api/appointments", headers=_auth(asha_token))
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

    def test_filter_by_patient_id(self, client, asha_token):
        """Filtering by patient_id=1 returns only that patient's appointments."""
        resp = client.get("/api/appointments?patient_id=1", headers=_auth(asha_token))
        assert resp.status_code == 200
        results = resp.json()
        for appt in results:
            assert appt["patient_id"] == 1


class TestUpdateAppointmentStatus:
    def test_patch_status_updates_to_completed(self, client, asha_token):
        """PATCH /api/appointments/{id}/status updates the appointment status."""
        # Create a fresh appointment to update
        create_resp = client.post(
            "/api/appointments",
            json={
                "patient_id": 2,
                "doctor_id": 1,
                "scheduled_date": _future_date(15),
                "scheduled_time": "12:00",
                "duration_minutes": 15,
                "consultation_type": "IN_PERSON",
            },
            headers=_auth(asha_token),
        )
        assert create_resp.status_code == 201
        appt_id = create_resp.json()["id"]

        # Update status to COMPLETED
        patch_resp = client.patch(
            f"/api/appointments/{appt_id}/status",
            json={"status": "COMPLETED"},
            headers=_auth(asha_token),
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["status"] == "COMPLETED"

    def test_patch_nonexistent_appointment_returns_404(self, client, asha_token):
        """PATCH on a non-existent appointment returns 404."""
        resp = client.patch(
            "/api/appointments/999999/status",
            json={"status": "COMPLETED"},
            headers=_auth(asha_token),
        )
        assert resp.status_code == 404

    def test_patch_status_to_cancelled(self, client, asha_token):
        """Appointment can be cancelled via PATCH /status."""
        create_resp = client.post(
            "/api/appointments",
            json={
                "patient_id": 3,
                "doctor_id": 2,
                "scheduled_date": _future_date(20),
                "scheduled_time": "14:30",
                "duration_minutes": 15,
                "consultation_type": "IN_PERSON",
            },
            headers=_auth(asha_token),
        )
        assert create_resp.status_code == 201
        appt_id = create_resp.json()["id"]

        patch_resp = client.patch(
            f"/api/appointments/{appt_id}/status",
            json={"status": "CANCELLED"},
            headers=_auth(asha_token),
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["status"] == "CANCELLED"
