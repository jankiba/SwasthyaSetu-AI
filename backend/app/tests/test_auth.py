"""
Tests for /api/auth endpoints.

Login uses OAuth2PasswordRequestForm, so credentials are sent as form data
(Content-Type: application/x-www-form-urlencoded) with field names
`username` and `password`.
"""

import pytest


class TestLogin:
    def test_valid_login_returns_200_and_token(self, client):
        """Valid credentials return 200 with a non-empty access_token."""
        resp = client.post(
            "/api/auth/login",
            data={"username": "patient@demo.com", "password": "Demo@1234"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert "access_token" in body
        assert body["access_token"]
        assert body["token_type"] == "bearer"

    def test_valid_login_returns_user_info(self, client):
        """Successful login response includes email, full_name, and role."""
        resp = client.post(
            "/api/auth/login",
            data={"username": "patient@demo.com", "password": "Demo@1234"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["email"] == "patient@demo.com"
        assert body["full_name"] == "Ramila Bhen"
        assert body["role"] == "PATIENT"

    def test_wrong_password_returns_401(self, client):
        """Wrong password is rejected with 401."""
        resp = client.post(
            "/api/auth/login",
            data={"username": "patient@demo.com", "password": "WrongPass!"},
        )
        assert resp.status_code == 401

    def test_unknown_email_returns_401(self, client):
        """Unregistered email is rejected with 401."""
        resp = client.post(
            "/api/auth/login",
            data={"username": "nobody@nowhere.com", "password": "Demo@1234"},
        )
        assert resp.status_code == 401

    def test_asha_login_returns_correct_role(self, client):
        """ASHA worker login returns ASHA_WORKER role."""
        resp = client.post(
            "/api/auth/login",
            data={"username": "asha@demo.com", "password": "Demo@1234"},
        )
        assert resp.status_code == 200
        assert resp.json()["role"] == "ASHA_WORKER"

    def test_phc_login_returns_correct_role(self, client):
        """PHC staff login returns PHC_STAFF role."""
        resp = client.post(
            "/api/auth/login",
            data={"username": "phc@demo.com", "password": "Demo@1234"},
        )
        assert resp.status_code == 200
        assert resp.json()["role"] == "PHC_STAFF"


class TestGetMe:
    def test_get_me_with_valid_token_returns_user_info(self, client, patient_token):
        """/api/auth/me with a valid Bearer token returns the current user."""
        resp = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {patient_token}"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["email"] == "patient@demo.com"
        assert body["role"] == "PATIENT"
        assert "id" in body

    def test_get_me_without_token_returns_401(self, client):
        """/api/auth/me without any token returns 401."""
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401

    def test_get_me_with_invalid_token_returns_401(self, client):
        """/api/auth/me with a garbage token returns 401."""
        resp = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer this.is.not.a.valid.token"},
        )
        assert resp.status_code == 401
