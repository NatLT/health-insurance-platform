from datetime import date
from flask import Blueprint, request, jsonify, abort
from app import db
from app.models.subscription import Subscription
from app.models.company import Company
from app.models.plan import Plan

bp = Blueprint("subscriptions", __name__)


@bp.get("/")
def list_subscriptions():
    subs = Subscription.query.order_by(Subscription.created_at.desc()).all()
    return jsonify([s.to_dict() for s in subs])


@bp.post("/")
def create_subscription():
    data = request.get_json()
    required = ["company_id", "plan_id", "start_date"]
    if missing := [f for f in required if not data.get(f)]:
        abort(400, f"Missing fields: {', '.join(missing)}")

    Company.query.get_or_404(data["company_id"])
    Plan.query.get_or_404(data["plan_id"])

    existing = Subscription.query.filter_by(
        company_id=data["company_id"], status="active"
    ).first()
    if existing:
        abort(409, "Company already has an active subscription")

    sub = Subscription(
        company_id=data["company_id"],
        plan_id=data["plan_id"],
        start_date=date.fromisoformat(data["start_date"]),
        billing_day=data.get("billing_day", 1),
    )
    db.session.add(sub)
    db.session.commit()
    return jsonify(sub.to_dict()), 201


@bp.get("/<int:sub_id>")
def get_subscription(sub_id):
    sub = Subscription.query.get_or_404(sub_id)
    return jsonify(sub.to_dict())


@bp.patch("/<int:sub_id>/cancel")
def cancel_subscription(sub_id):
    sub = Subscription.query.get_or_404(sub_id)
    if sub.status != "active":
        abort(400, f"Subscription is already '{sub.status}'")
    data = request.get_json() or {}
    sub.status = "cancelled"
    sub.end_date = date.fromisoformat(data["end_date"]) if data.get("end_date") else date.today()
    db.session.commit()
    return jsonify(sub.to_dict())


@bp.patch("/<int:sub_id>/change-plan")
def change_plan(sub_id):
    """Upgrade or downgrade the plan for an active subscription."""
    sub = Subscription.query.get_or_404(sub_id)
    if sub.status != "active":
        abort(400, "Can only change plan on active subscription")

    data = request.get_json()
    plan_id = data.get("plan_id")
    if not plan_id:
        abort(400, "plan_id required")

    Plan.query.get_or_404(plan_id)
    sub.plan_id = plan_id
    db.session.commit()
    return jsonify(sub.to_dict())
