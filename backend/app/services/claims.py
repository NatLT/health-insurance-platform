"""
Claims Service
==============
Handles reimbursement processing for health insurance claims.

Coverage rates come from the member's active plan (Plan model).
The reimbursement = amount_claimed * coverage_rate_for_category.
"""

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from app import db
from app.models.claim import Claim
from app.models.member import Member
from app.models.subscription import Subscription


class ClaimsService:

    def _get_coverage_rate(self, subscription: Subscription, category: str) -> Decimal:
        """Return the coverage percentage for the given category from the plan."""
        plan = subscription.plan
        mapping = {
            "general": plan.coverage_general,
            "specialist": plan.coverage_specialist,
            "dental": plan.coverage_dental,
            "optical": plan.coverage_optical,
            "pharmacy": plan.coverage_pharmacy,
            "hospital": plan.coverage_specialist,  # hospital uses specialist rate
        }
        rate = mapping.get(category, plan.coverage_general)
        return Decimal(str(rate)) / Decimal("100")

    def _get_active_subscription(self, member: Member) -> Subscription | None:
        """Return the current active subscription for the member's company."""
        return Subscription.query.filter_by(
            company_id=member.company_id, status="active"
        ).first()

    def submit_claim(
        self, member_id: int, category: str, amount: Decimal, description: str = ""
    ) -> Claim:
        """Submit a new claim. Status starts as 'pending'."""
        member = Member.query.get_or_404(member_id)
        claim = Claim(
            member_id=member_id,
            category=category,
            description=description,
            amount_claimed=amount,
            status="pending",
        )
        db.session.add(claim)
        db.session.commit()
        return claim

    def approve_claim(self, claim_id: int) -> Claim:
        """
        Approve a claim and compute the reimbursed amount based on the plan's
        coverage rate for the claim's category.
        """
        claim = Claim.query.get_or_404(claim_id)
        if claim.status != "pending":
            raise ValueError(f"Cannot approve claim with status '{claim.status}'")

        subscription = self._get_active_subscription(claim.member)
        if not subscription:
            raise ValueError("No active subscription found for this member's company")

        coverage_rate = self._get_coverage_rate(subscription, claim.category)
        amount_reimbursed = (
            Decimal(str(claim.amount_claimed)) * coverage_rate
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        claim.status = "approved"
        claim.amount_reimbursed = amount_reimbursed
        claim.processed_at = datetime.utcnow()
        db.session.commit()
        return claim

    def reject_claim(self, claim_id: int, reason: str) -> Claim:
        """Reject a claim with an explicit reason."""
        claim = Claim.query.get_or_404(claim_id)
        if claim.status != "pending":
            raise ValueError(f"Cannot reject claim with status '{claim.status}'")

        claim.status = "rejected"
        claim.rejection_reason = reason
        claim.processed_at = datetime.utcnow()
        db.session.commit()
        return claim

    def reimburse_claim(self, claim_id: int) -> Claim:
        """Mark an approved claim as reimbursed (payment sent)."""
        claim = Claim.query.get_or_404(claim_id)
        if claim.status != "approved":
            raise ValueError(f"Cannot reimburse claim with status '{claim.status}'")

        claim.status = "reimbursed"
        claim.reimbursed_at = datetime.utcnow()
        db.session.commit()
        return claim


claims_service = ClaimsService()
