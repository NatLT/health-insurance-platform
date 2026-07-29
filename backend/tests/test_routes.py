"""
Route-level integration tests.

These tests run against an in-memory SQLite database seeded by conftest.py.
They check HTTP status codes, response shapes, and validation behaviour.
"""

import pytest
from app.models import Plan, Company, Subscription, Member
from app import db as _db
from datetime import date, datetime


# ── helpers ──────────────────────────────────────────────────────────────────

def json(response):
    return response.get_json()


# ── /api/companies ────────────────────────────────────────────────────────────

class TestCompanies:
    def test_list_returns_200(self, client):
        r = client.get("/api/companies/")
        assert r.status_code == 200
        assert isinstance(json(r), list)
        assert len(json(r)) >= 1

    def test_create_company(self, client):
        payload = {"name": "Beta Corp", "siret": "98765432109876", "email": "rh@beta.fr"}
        r = client.post("/api/companies/", json=payload)
        assert r.status_code == 201
        data = json(r)
        assert data["name"] == "Beta Corp"
        assert "id" in data

    def test_create_missing_field_returns_400(self, client):
        r = client.post("/api/companies/", json={"name": "Gamma"})
        assert r.status_code == 400


# ── /api/plans ────────────────────────────────────────────────────────────────

class TestPlans:
    def test_list_returns_200(self, client):
        r = client.get("/api/plans/")
        assert r.status_code == 200
        assert isinstance(json(r), list)
        assert len(json(r)) >= 2

    def test_plan_has_expected_fields(self, client):
        r = client.get("/api/plans/")
        plan = json(r)[0]
        for field in ("id", "name", "price_per_member"):
            assert field in plan
        # coverage is returned as a nested dict
        assert "coverage" in plan
        assert "general" in plan["coverage"]


# ── /api/invoices ─────────────────────────────────────────────────────────────

class TestInvoiceList:
    def test_list_empty_initially(self, client):
        r = client.get("/api/invoices/")
        assert r.status_code == 200
        data = json(r)
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "pages" in data

    def test_filter_invalid_status_returns_400(self, client):
        r = client.get("/api/invoices/?status=invalid")
        assert r.status_code == 400

    def test_valid_status_filter_accepted(self, client):
        for status in ("pending", "paid", "failed", "void"):
            r = client.get(f"/api/invoices/?status={status}")
            assert r.status_code == 200

    def test_pagination_defaults(self, client):
        r = client.get("/api/invoices/")
        data = json(r)
        assert data["page"] == 1
        assert data["per_page"] == 20

    def test_pagination_custom(self, client):
        r = client.get("/api/invoices/?page=1&per_page=5")
        data = json(r)
        assert data["per_page"] == 5

    def test_per_page_capped_at_100(self, client):
        r = client.get("/api/invoices/?per_page=999")
        data = json(r)
        assert data["per_page"] == 100


class TestInvoiceGenerate:
    def test_generate_invoice(self, client, app):
        """Generate an invoice for the seeded subscription."""
        with app.app_context():
            sub = Subscription.query.first()
            sub_id = sub.id

        r = client.post("/api/invoices/generate", json={
            "subscription_id": sub_id,
            "year": 2026,
            "month": 5,
        })
        assert r.status_code == 201
        data = json(r)
        assert data["subscription_id"] == sub_id
        assert "amount" in data
        assert "period_start" in data
        assert data["period_start"].startswith("2026-05")
        assert "line_items" in data

    def test_generate_invalid_month_returns_400(self, client, app):
        with app.app_context():
            sub_id = Subscription.query.first().id
        r = client.post("/api/invoices/generate", json={
            "subscription_id": sub_id,
            "year": 2026,
            "month": 13,
        })
        assert r.status_code == 400

    def test_generate_invalid_year_returns_400(self, client, app):
        with app.app_context():
            sub_id = Subscription.query.first().id
        r = client.post("/api/invoices/generate", json={
            "subscription_id": sub_id,
            "year": 1900,
            "month": 6,
        })
        assert r.status_code == 400

    def test_generate_missing_fields_returns_400(self, client):
        r = client.post("/api/invoices/generate", json={"year": 2026})
        assert r.status_code == 400

    def test_generate_nonexistent_subscription_returns_404(self, client):
        r = client.post("/api/invoices/generate", json={
            "subscription_id": 999999,
            "year": 2026,
            "month": 6,
        })
        assert r.status_code == 404

    def test_run_billing_cycle_is_idempotent(self, client, app):
        """run-billing-cycle skips subscriptions already invoiced for the period."""
        r1 = client.post("/api/invoices/run-billing-cycle", json={"year": 2026, "month": 8})
        assert r1.status_code == 201
        count_first = json(r1)["generated"]

        r2 = client.post("/api/invoices/run-billing-cycle", json={"year": 2026, "month": 8})
        assert r2.status_code == 201
        # Second run should generate 0 new invoices (already billed)
        assert json(r2)["generated"] == 0


class TestInvoiceActions:
    @pytest.fixture
    def invoice_id(self, client, app):
        with app.app_context():
            sub_id = Subscription.query.first().id
        r = client.post("/api/invoices/generate", json={
            "subscription_id": sub_id,
            "year": 2026,
            "month": 3,
        })
        assert r.status_code == 201
        return json(r)["id"]

    def test_mark_paid(self, client, invoice_id):
        r = client.patch(f"/api/invoices/{invoice_id}/mark-paid")
        assert r.status_code == 200
        assert json(r)["status"] == "paid"

    def test_cannot_mark_paid_twice(self, client, invoice_id):
        client.patch(f"/api/invoices/{invoice_id}/mark-paid")
        r = client.patch(f"/api/invoices/{invoice_id}/mark-paid")
        assert r.status_code == 400

    def test_void_invoice(self, client, app):
        with app.app_context():
            sub_id = Subscription.query.first().id
        r = client.post("/api/invoices/generate", json={
            "subscription_id": sub_id,
            "year": 2026,
            "month": 2,
        })
        inv_id = json(r)["id"]
        rv = client.patch(f"/api/invoices/{inv_id}/void")
        assert rv.status_code == 200
        assert json(rv)["status"] == "void"

    def test_cannot_void_paid_invoice(self, client, invoice_id):
        client.patch(f"/api/invoices/{invoice_id}/mark-paid")
        r = client.patch(f"/api/invoices/{invoice_id}/void")
        assert r.status_code == 400

    def test_get_invoice_by_id(self, client, invoice_id):
        r = client.get(f"/api/invoices/{invoice_id}")
        assert r.status_code == 200
        assert json(r)["id"] == invoice_id

    def test_get_nonexistent_invoice_returns_404(self, client):
        r = client.get("/api/invoices/999999")
        assert r.status_code == 404


# ── /api/claims ───────────────────────────────────────────────────────────────

class TestClaimsList:
    def test_list_returns_200(self, client):
        r = client.get("/api/claims/")
        assert r.status_code == 200
        data = json(r)
        assert "items" in data
        assert "total" in data

    def test_filter_invalid_status_returns_400(self, client):
        r = client.get("/api/claims/?status=bad")
        assert r.status_code == 400

    def test_valid_status_filter(self, client):
        for status in ("pending", "approved", "rejected", "reimbursed"):
            r = client.get(f"/api/claims/?status={status}")
            assert r.status_code == 200

    def test_filter_invalid_category_returns_400(self, client):
        r = client.get("/api/claims/?category=unknown")
        assert r.status_code == 400

    def test_per_page_capped_at_100(self, client):
        r = client.get("/api/claims/?per_page=500")
        assert json(r)["per_page"] == 100


class TestClaimsStateMachine:
    @pytest.fixture
    def member_id(self, app):
        with app.app_context():
            return Member.query.first().id

    def _submit(self, client, member_id):
        return client.post("/api/claims/", json={
            "member_id": member_id,
            "category": "dental",
            "amount_claimed": 150.00,
            "description": "Crown",
        })

    def test_submit_claim(self, client, member_id):
        r = self._submit(client, member_id)
        assert r.status_code == 201
        data = json(r)
        assert data["status"] == "pending"
        assert data["category"] == "dental"

    def test_submit_invalid_category_returns_400(self, client, member_id):
        r = client.post("/api/claims/", json={
            "member_id": member_id,
            "category": "cosmetic",
            "amount_claimed": 50.00,
        })
        assert r.status_code == 400

    def test_submit_missing_fields_returns_400(self, client):
        r = client.post("/api/claims/", json={"member_id": 1})
        assert r.status_code == 400

    def test_full_approval_flow(self, client, member_id):
        claim_id = json(self._submit(client, member_id))["id"]

        # Approve
        r = client.patch(f"/api/claims/{claim_id}/approve")
        assert r.status_code == 200
        data = json(r)
        assert data["status"] == "approved"
        assert data["amount_reimbursed"] is not None

        # Reimburse
        r = client.patch(f"/api/claims/{claim_id}/reimburse")
        assert r.status_code == 200
        assert json(r)["status"] == "reimbursed"

    def test_rejection_flow(self, client, member_id):
        claim_id = json(self._submit(client, member_id))["id"]
        r = client.patch(f"/api/claims/{claim_id}/reject", json={"reason": "Not covered"})
        assert r.status_code == 200
        assert json(r)["status"] == "rejected"

    def test_cannot_approve_rejected_claim(self, client, member_id):
        claim_id = json(self._submit(client, member_id))["id"]
        client.patch(f"/api/claims/{claim_id}/reject", json={"reason": "Out of scope"})
        r = client.patch(f"/api/claims/{claim_id}/approve")
        assert r.status_code == 400

    def test_cannot_reimburse_pending_claim(self, client, member_id):
        claim_id = json(self._submit(client, member_id))["id"]
        r = client.patch(f"/api/claims/{claim_id}/reimburse")
        assert r.status_code == 400

    def test_get_claim_by_id(self, client, member_id):
        claim_id = json(self._submit(client, member_id))["id"]
        r = client.get(f"/api/claims/{claim_id}")
        assert r.status_code == 200
        assert json(r)["id"] == claim_id

    def test_get_nonexistent_claim_returns_404(self, client):
        r = client.get("/api/claims/999999")
        assert r.status_code == 404


# ── Error handlers ────────────────────────────────────────────────────────────

class TestErrorHandlers:
    def test_404_returns_json(self, client):
        r = client.get("/api/nonexistent-route")
        assert r.status_code == 404
        data = json(r)
        assert "error" in data

    def test_405_returns_json(self, client):
        # POST is not a registered method on /api/plans/<id>
        r = client.delete("/api/plans/1")
        assert r.status_code == 405
        data = json(r)
        assert "error" in data
