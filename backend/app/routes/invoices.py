from flask import Blueprint, request, jsonify, abort
from datetime import datetime
from app import db
from app.models.invoice import Invoice
from app.models.subscription import Subscription
from app.services.billing import billing_engine

bp = Blueprint("invoices", __name__)


@bp.get("/")
def list_invoices():
    invoices = Invoice.query.order_by(Invoice.issued_at.desc()).all()
    return jsonify([i.to_dict() for i in invoices])


@bp.get("/<int:invoice_id>")
def get_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return jsonify(invoice.to_dict())


@bp.post("/generate")
def generate_invoice():
    """
    Generate an invoice for a subscription and billing period.

    Body:
      - subscription_id (int)
      - year (int)
      - month (int)   — generates for the full calendar month
    """
    data = request.get_json()
    required = ["subscription_id", "year", "month"]
    if missing := [f for f in required if data.get(f) is None]:
        abort(400, f"Missing fields: {', '.join(missing)}")

    sub = Subscription.query.get_or_404(data["subscription_id"])
    if sub.status != "active":
        abort(400, "Subscription is not active")

    invoice = billing_engine.generate_monthly_invoice(sub, data["year"], data["month"])
    return jsonify(invoice.to_dict()), 201


@bp.post("/run-billing-cycle")
def run_billing_cycle():
    """Trigger billing for all active subscriptions for a given month."""
    data = request.get_json()
    year = data.get("year")
    month = data.get("month")
    if not year or not month:
        abort(400, "year and month required")

    invoices = billing_engine.run_billing_cycle(year, month)
    return jsonify({
        "generated": len(invoices),
        "invoices": [i.to_dict() for i in invoices],
    }), 201


@bp.patch("/<int:invoice_id>/mark-paid")
def mark_paid(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    if invoice.status not in ("pending", "failed"):
        abort(400, f"Cannot mark invoice as paid (current status: {invoice.status})")
    invoice.status = "paid"
    invoice.paid_at = datetime.utcnow()
    db.session.commit()
    return jsonify(invoice.to_dict())


@bp.patch("/<int:invoice_id>/void")
def void_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    if invoice.status == "paid":
        abort(400, "Cannot void a paid invoice")
    invoice.status = "void"
    db.session.commit()
    return jsonify(invoice.to_dict())
