"""
Billing Engine
==============
Computes invoices for health insurance subscriptions.

Key concepts:
- A subscription links a company to a plan (price_per_member/month).
- Each billing period = one calendar month.
- Members who join or leave mid-period are billed on a pro-rata basis:
    prorate_factor = active_days / days_in_period
- The invoice total = sum of (price_per_member * prorate_factor) for each member
  who was active at any point during the period.
"""

import calendar
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

from app import db
from app.models.invoice import Invoice, InvoiceLineItem
from app.models.member import Member
from app.models.subscription import Subscription


class BillingEngine:

    # ------------------------------------------------------------------
    # Core calculation
    # ------------------------------------------------------------------

    def compute_prorate_factor(
        self,
        member_start: date,
        member_end: date | None,
        period_start: date,
        period_end: date,
    ) -> Decimal:
        """
        Return the fraction of the billing period during which the member was active.

        Examples
        --------
        Full period (30 days):                          → 1.000000
        Joined on day 16 of a 30-day period:            → 0.500000
        Left on day 10 of a 30-day period:              → 0.333333
        Entirely outside the period:                    → 0.000000
        """
        effective_end = member_end if member_end else period_end
        active_start = max(member_start, period_start)
        active_end = min(effective_end, period_end)

        if active_start > active_end:
            return Decimal("0")

        days_active = (active_end - active_start).days + 1
        days_in_period = (period_end - period_start).days + 1
        return (Decimal(days_active) / Decimal(days_in_period)).quantize(
            Decimal("0.000001"), rounding=ROUND_HALF_UP
        )

    def period_bounds(self, year: int, month: int) -> tuple[date, date]:
        """Return (first_day, last_day) for the given month."""
        first = date(year, month, 1)
        last = date(year, month, calendar.monthrange(year, month)[1])
        return first, last

    # ------------------------------------------------------------------
    # Invoice generation
    # ------------------------------------------------------------------

    def generate_invoice(
        self,
        subscription: Subscription,
        period_start: date,
        period_end: date,
    ) -> Invoice:
        """
        Generate and persist an invoice for a subscription over [period_start, period_end].

        Steps:
        1. Fetch all members active at any point during the period.
        2. Compute pro-rata factor per member.
        3. Build one InvoiceLineItem per member.
        4. Sum to total, persist Invoice + LineItems, return Invoice.
        """
        members = Member.query.filter(
            Member.company_id == subscription.company_id,
            Member.joined_at <= datetime.combine(period_end, datetime.max.time()),
            db.or_(
                Member.left_at.is_(None),
                Member.left_at >= datetime.combine(period_start, datetime.min.time()),
            ),
        ).all()

        line_items = []
        total = Decimal("0")

        for member in members:
            member_start = member.joined_at.date()
            member_end = member.left_at.date() if member.left_at else None

            factor = self.compute_prorate_factor(
                member_start, member_end, period_start, period_end
            )
            if factor == Decimal("0"):
                continue

            unit_price = Decimal(str(subscription.plan.price_per_member))
            amount = (unit_price * factor).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )

            line_items.append(
                InvoiceLineItem(
                    member_id=member.id,
                    description=f"{member.first_name} {member.last_name}",
                    quantity=1,
                    unit_price=unit_price,
                    prorate_factor=factor,
                    amount=amount,
                )
            )
            total += amount

        due_at = datetime.combine(period_end + timedelta(days=15), datetime.min.time())
        invoice = Invoice(
            subscription_id=subscription.id,
            company_id=subscription.company_id,
            amount=total,
            period_start=period_start,
            period_end=period_end,
            status="pending",
            due_at=due_at,
        )
        invoice.line_items = line_items

        db.session.add(invoice)
        db.session.commit()
        return invoice

    def generate_monthly_invoice(
        self, subscription: Subscription, year: int, month: int
    ) -> Invoice:
        """Shortcut: generate invoice for a full calendar month."""
        period_start, period_end = self.period_bounds(year, month)
        return self.generate_invoice(subscription, period_start, period_end)

    # ------------------------------------------------------------------
    # Batch: generate invoices for all active subscriptions
    # ------------------------------------------------------------------

    def run_billing_cycle(self, year: int, month: int) -> list[Invoice]:
        """
        Generate invoices for all active subscriptions for the given month.
        Skips subscriptions that already have an invoice for this period.
        """
        period_start, period_end = self.period_bounds(year, month)
        active_subs = Subscription.query.filter_by(status="active").all()

        invoices = []
        for sub in active_subs:
            already_invoiced = Invoice.query.filter(
                Invoice.subscription_id == sub.id,
                Invoice.period_start == period_start,
            ).first()
            if already_invoiced:
                continue
            invoice = self.generate_invoice(sub, period_start, period_end)
            invoices.append(invoice)

        return invoices


billing_engine = BillingEngine()
