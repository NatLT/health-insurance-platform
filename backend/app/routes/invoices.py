from flask import Blueprint, request, jsonify, abort
from datetime import datetime
from app import db
from app.models.invoice import Invoice
from app.models.subscription import Subscription
from app.services.billing import billing_engine

bp = Blueprint("invoices", __name__)

VALID_STATUSES = {"pending", "paid", "failed", "void"}


@bp.get("/")
def list_invoices():
    """
    List invoices with optional filters and pagination.

    Query params:
      status      — filter by status (pending, paid, failed, void)
      company_id  — filter by company
      page        — page number (default: 1)
      per_page    — items per page (default: 20, max: 100)
    """
    status = request.args.get("status")
    company_id = request.args.get("company_id", type=int)
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)

    if status and status not in VALID_STATUSES:
        abort(400, f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}")

    query = Invoice.query.order_by(Invoice.issued_at.desc())
    if status:
        query = query.filter_by(status=status)
    if company_id:
        query = query.filter_by(company_id=company_id)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "items": [i.to_dict() for i in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "per_page": per_page,
        "pages": pagination.pages,
    })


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
    data = request.get_json() or {}
    required = ["subscription_id", "year", "month"]
    if missing := [f for f in required if data.get(f) is None]:
        abort(400, f"Missing fields: {', '.join(missing)}")

    year, month = data["year"], data["month"]
    if not (1 <= month <= 12):
        abort(400, "month must be between 1 and 12")
    if year < 2000 or year > 2100:
        abort(400, "year out of valid range")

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