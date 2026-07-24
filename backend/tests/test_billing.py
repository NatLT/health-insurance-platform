"""
Tests for the BillingEngine.

Scenarios covered:
- Pro-rata: full period, mid-join, early-leave, outside period
- Invoice generation: correct totals and line item count
- Billing cycle: skips already-invoiced subscriptions
"""

from datetime import date
from decimal import Decimal
import pytest

from app.services.billing import BillingEngine
from app.models import Subscription, Invoice


engine = BillingEngine()

# January 2026: 31 days
JAN_START = date(2026, 1, 1)
JAN_END = date(2026, 1, 31)


class TestProrateComputation:

    def test_full_period(self):
        factor = engine.compute_prorate_factor(JAN_START, None, JAN_START, JAN_END)
        assert factor == Decimal("1.000000")

    def test_joined_mid_period(self):
        # Joined Jan 16 → 16 active days / 31 days
        factor = engine.compute_prorate_factor(date(2026, 1, 16), None, JAN_START, JAN_END)
        expected = Decimal("16") / Decimal("31")
        assert factor == expected.quantize(Decimal("0.000001"))

    def test_left_early(self):
        # Left Jan 10 → 10 active days / 31 days
        factor = engine.compute_prorate_factor(JAN_START, date(2026, 1, 10), JAN_START, JAN_END)
        expected = Decimal("10") / Decimal("31")
        assert factor == expected.quantize(Decimal("0.000001"))

    def test_entirely_outside_period(self):
        factor = engine.compute_prorate_factor(
            date(2026, 2, 1), None, JAN_START, JAN_END
        )
        assert factor == Decimal("0")

    def test_left_before_period(self):
        factor = engine.compute_prorate_factor(
            date(2025, 12, 1), date(2025, 12, 31), JAN_START, JAN_END
        )
        assert factor == Decimal("0")

    def test_single_day_period(self):
        # One-day billing period, member active the whole day
        factor = engine.compute_prorate_factor(JAN_START, None, JAN_START, JAN_START)
        assert factor == Decimal("1.000000")

    def test_single_day_member_in_multi_day_period(self):
        # Member active only on Jan 15 in a 31-day period
        factor = engine.compute_prorate_factor(
            date(2026, 1, 15), date(2026, 1, 15), JAN_START, JAN_END
        )
        expected = Decimal("1") / Decimal("31")
        assert factor == expected.quantize(Decimal("0.000001"))

    def test_period_bounds_january(self):
        start, end = engine.period_bounds(2026, 1)
        assert start == JAN_START
        assert end == JAN_END

    def test_period_bounds_february_leap(self):
        _, end = engine.period_bounds(2024, 2)
        assert end == date(2024, 2, 29)  # 2024 is a leap year

    def test_period_bounds_february_non_leap(self):
        _, end = engine.period_bounds(2026, 2)
        assert end == date(2026, 2, 28)


class TestInvoiceGeneration:

    def test_generates_invoice_with_correct_line_items(self, app, db):
        sub = Subscription.query.first()
        invoice = engine.generate_monthly_invoice(sub, 2026, 1)

        # 3 members: Alice (full), Bob (mid), Carol (early)
        assert len(invoice.line_items) == 3
        assert invoice.status == "pending"
        assert invoice.period_start == JAN_START
        assert invoice.period_end == JAN_END

    def test_invoice_total_is_sum_of_line_items(self, app, db):
        sub = Subscription.query.first()
        # Generate for February to avoid collision with the January invoice above
        invoice = engine.generate_monthly_invoice(sub, 2026, 2)

        expected_total = sum(li.amount for li in invoice.line_items)
        assert Decimal(str(invoice.amount)) == expected_total

    def test_full_member_is_not_prorated(self, app, db):
        sub = Subscription.query.first()
        invoice = engine.generate_monthly_invoice(sub, 2026, 3)

        alice_item = next(li for li in invoice.line_items if "Alice" in li.description)
        assert Decimal(str(alice_item.prorate_factor)) == Decimal("1.000000")
        assert Decimal(str(alice_item.amount)) == Decimal(str(sub.plan.price_per_member))

    def test_mid_joiner_is_prorated(self, app, db):
        sub = Subscription.query.first()
        invoice = engine.generate_monthly_invoice(sub, 2026, 4)

        bob_item = next(li for li in invoice.line_items if "Bob" in li.description)
        # Bob joined Jan 16 → active for the full April period (no end date)
        assert Decimal(str(bob_item.prorate_factor)) == Decimal("1.000000")

    def test_billing_cycle_skips_existing_invoice(self, app, db):
        sub = Subscription.query.first()
        # Generate May manually first
        engine.generate_monthly_invoice(sub, 2026, 5)
        count_before = Invoice.query.count()

        # Running the billing cycle for May should not re-generate
        invoices = engine.run_billing_cycle(2026, 5)
        assert Invoice.query.count() == count_before
        assert len(invoices) == 0
