from flask import Blueprint, request, jsonify, abort
from app import db
from app.models.plan import Plan

bp = Blueprint("plans", __name__)


@bp.get("/")
def list_plans():
    plans = Plan.query.order_by(Plan.price_per_member).all()
    return jsonify([p.to_dict() for p in plans])


@bp.post("/")
def create_plan():
    data = request.get_json()
    required = ["name", "price_per_member"]
    if missing := [f for f in required if data.get(f) is None]:
        abort(400, f"Missing fields: {', '.join(missing)}")

    plan = Plan(
        name=data["name"],
        description=data.get("description", ""),
        price_per_member=data["price_per_member"],
        coverage_general=data.get("coverage_general", 70),
        coverage_specialist=data.get("coverage_specialist", 80),
        coverage_dental=data.get("coverage_dental", 50),
        coverage_optical=data.get("coverage_optical", 60),
        coverage_pharmacy=data.get("coverage_pharmacy", 65),
    )
    db.session.add(plan)
    db.session.commit()
    return jsonify(plan.to_dict()), 201


@bp.get("/<int:plan_id>")
def get_plan(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    return jsonify(plan.to_dict())
