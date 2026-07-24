"""Tests for the ClaimsService."""

from decimal import Decimal
import pytest
from app.models import Member, Claim
from app.services.claims import claims_service


class TestClaimsService:

    def _get_active_member_id(self, db):
        member = Member.query.filter_by(last_name="Dupont").first()
        assert member is not None
        return member.id

    def test_submit_claim_creates_pending(self, app, db):
        member_id = self._get_active_member_id(db)
        claim = claims_service.submit_claim(member_id, "general", Decimal("45.00"))
        assert claim.status == "pending"
        assert claim.amount_claimed == Decimal("45.00")
        assert claim.amount_reimbursed is None

    def test_approve_claim_computes_reimbursement(self, app, db):
        member_id = self._get_active_member_id(db)
        claim = claims_service.submit_claim(member_id, "dental", Decimal("200.00"))
        approved = claims_service.approve_claim(claim.id)

        # Plan Essential: dental coverage = 40%
        assert approved.status == "approved"
        assert approved.amount_reimbursed == Decimal("80.00")

    def test_approve_general_coverage(self, app, db):
        member_id = self._get_active_member_id(db)
        claim = claims_service.submit_claim(member_id, "general", Decimal("100.00"))
        approved = claims_service.approve_claim(claim.id)

        # Plan Essential: general coverage = 70%
        assert approved.amount_reimbursed == Decimal("70.00")

    def test_reject_claim(self, app, db):
        member_id = self._get_active_member_id(db)
        claim = claims_service.submit_claim(member_id, "optical", Decimal("150.00"))
        rejected = claims_service.reject_claim(claim.id, "Receipt missing")

        assert rejected.status == "rejected"
        assert rejected.rejection_reason == "Receipt missing"
        assert rejected.amount_reimbursed is None

    def test_reimburse_approved_claim(self, app, db):
        member_id = self._get_active_member_id(db)
        claim = claims_service.submit_claim(member_id, "pharmacy", Decimal("30.00"))
        claims_service.approve_claim(claim.id)
        reimbursed = claims_service.reimburse_claim(claim.id)

        assert reimbursed.status == "reimbursed"
        assert reimbursed.reimbursed_at is not None

    def test_cannot_approve_already_approved(self, app, db):
        member_id = self._get_active_member_id(db)
        claim = claims_service.submit_claim(member_id, "specialist", Decimal("80.00"))
        claims_service.approve_claim(claim.id)

        with pytest.raises(ValueError, match="Cannot approve"):
            claims_service.approve_claim(claim.id)

    def test_cannot_reimburse_pending(self, app, db):
        member_id = self._get_active_member_id(db)
        claim = claims_service.submit_claim(member_id, "general", Decimal("50.00"))

        with pytest.raises(ValueError, match="Cannot reimburse"):
            claims_service.reimburse_claim(claim.id)
