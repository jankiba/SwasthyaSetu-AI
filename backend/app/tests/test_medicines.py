"""
Tests for medicine and medicine-stock endpoints.

Covers:
  GET   /api/medicines              – list all medicines
  GET   /api/medicine-stock         – list stock records
  PATCH /api/medicine-stock/{id}    – update stock quantity

The seed data includes:
  - 15 medicines
  - Several LOW_STOCK and OUT_OF_STOCK entries at Waghai PHC
"""

import pytest


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


class TestListMedicines:
    def test_returns_list_with_at_least_10_medicines(self, client, phc_token):
        """GET /api/medicines returns at least 10 medicines (15 are seeded)."""
        resp = client.get("/api/medicines", headers=_auth(phc_token))
        assert resp.status_code == 200
        medicines = resp.json()
        assert isinstance(medicines, list)
        assert len(medicines) >= 10

    def test_medicine_record_has_correct_shape(self, client, phc_token):
        """Each medicine record has id, name, and unit."""
        resp = client.get("/api/medicines", headers=_auth(phc_token))
        assert resp.status_code == 200
        med = resp.json()[0]
        for field in ("id", "name", "unit"):
            assert field in med, f"Missing field: {field}"

    def test_seeded_paracetamol_is_present(self, client, phc_token):
        """Paracetamol 500mg from the seed is present in the medicine list."""
        resp = client.get("/api/medicines", headers=_auth(phc_token))
        assert resp.status_code == 200
        names = [m["name"] for m in resp.json()]
        assert any("Paracetamol" in n for n in names)

    def test_medicines_requires_auth(self, client):
        """GET /api/medicines returns 401 without authentication."""
        resp = client.get("/api/medicines")
        assert resp.status_code == 401


class TestMedicineStock:
    def test_returns_stock_data(self, client, phc_token):
        """GET /api/medicine-stock returns a list of stock records."""
        resp = client.get("/api/medicine-stock", headers=_auth(phc_token))
        assert resp.status_code == 200
        stock = resp.json()
        assert isinstance(stock, list)
        assert len(stock) >= 1

    def test_stock_record_has_correct_shape(self, client, phc_token):
        """Each stock record has the expected fields including stock_status."""
        resp = client.get("/api/medicine-stock", headers=_auth(phc_token))
        assert resp.status_code == 200
        record = resp.json()[0]
        for field in ("id", "medicine_id", "phc_id",
                      "available_quantity", "minimum_threshold", "stock_status"):
            assert field in record, f"Missing field: {field}"

    def test_seeded_data_contains_low_stock_entry(self, client, phc_token):
        """At least one seeded stock entry has stock_status == LOW_STOCK."""
        resp = client.get("/api/medicine-stock", headers=_auth(phc_token))
        assert resp.status_code == 200
        statuses = [s["stock_status"] for s in resp.json()]
        assert "LOW_STOCK" in statuses, (
            f"Expected at least one LOW_STOCK entry, found statuses: {set(statuses)}"
        )

    def test_seeded_data_contains_out_of_stock_entry(self, client, phc_token):
        """At least one seeded stock entry has stock_status == OUT_OF_STOCK."""
        resp = client.get("/api/medicine-stock", headers=_auth(phc_token))
        assert resp.status_code == 200
        statuses = [s["stock_status"] for s in resp.json()]
        assert "OUT_OF_STOCK" in statuses, (
            f"Expected at least one OUT_OF_STOCK entry, found statuses: {set(statuses)}"
        )

    def test_filter_by_phc_id(self, client, phc_token):
        """Filtering by phc_id=1 returns only that PHC's stock records."""
        resp = client.get("/api/medicine-stock?phc_id=1", headers=_auth(phc_token))
        assert resp.status_code == 200
        records = resp.json()
        for record in records:
            assert record["phc_id"] == 1

    def test_stock_requires_auth(self, client):
        """GET /api/medicine-stock returns 401 without authentication."""
        resp = client.get("/api/medicine-stock")
        assert resp.status_code == 401


class TestUpdateMedicineStock:
    def test_patch_stock_quantity_updates_successfully(self, client, phc_token):
        """PATCH /api/medicine-stock/{id} updates the available_quantity."""
        # Get the first stock entry id
        list_resp = client.get("/api/medicine-stock", headers=_auth(phc_token))
        assert list_resp.status_code == 200
        stock_id = list_resp.json()[0]["id"]

        # Update it
        patch_resp = client.patch(
            f"/api/medicine-stock/{stock_id}",
            json={"available_quantity": 500},
            headers=_auth(phc_token),
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["available_quantity"] == 500

    def test_patch_stock_reflects_new_status(self, client, phc_token):
        """
        Setting available_quantity to 0 makes the stock_status OUT_OF_STOCK.
        """
        # Find an IN_STOCK entry to modify
        list_resp = client.get("/api/medicine-stock", headers=_auth(phc_token))
        assert list_resp.status_code == 200
        stocks = list_resp.json()
        # Pick any stock entry with a high quantity (guaranteed IN_STOCK after previous test)
        target = next(
            (s for s in stocks if s["available_quantity"] > 0),
            None,
        )
        assert target is not None, "No stock entry with quantity > 0 found"

        patch_resp = client.patch(
            f"/api/medicine-stock/{target['id']}",
            json={"available_quantity": 0},
            headers=_auth(phc_token),
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["stock_status"] == "OUT_OF_STOCK"

    def test_patch_nonexistent_stock_returns_404(self, client, phc_token):
        """PATCH on a non-existent stock id returns 404."""
        resp = client.patch(
            "/api/medicine-stock/999999",
            json={"available_quantity": 100},
            headers=_auth(phc_token),
        )
        assert resp.status_code == 404

    def test_patch_stock_requires_auth(self, client):
        """PATCH /api/medicine-stock/{id} returns 401 without auth."""
        resp = client.patch(
            "/api/medicine-stock/1",
            json={"available_quantity": 100},
        )
        assert resp.status_code == 401
