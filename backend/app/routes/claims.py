from decimal import Decimal
from flask import Blueprint, request, jsonify, abort
from app.models.claim import Claim, CLAIM_CATEGORIES
from app.services.claims import claims_service

bp = Blueprint("claims", __name__)


@bp.get("/")
def list_claims():
    status = request.args.get("status")
    query = Claim.query.order_by(Claim.submitted_at.desc())
    if status:
        query = query.filter_by(status=status)
    return jsonify([c.to_dict() for c in query.all()])


@bp.post("/")
def submit_claim():
    data = request.get_json()
    required = ["member_id", "category", "amount_claimed"]
    if missing := [f for f in required if data.get(f) is None]:
        abort(400, f"Missing fields: {', '.join(missing)}")

    if data["category"] not in CLAIM_CATEGORIES:
        abort(400, f"Invalid category. Must be one of: {', '.join(CLAIM_CATEGORIES)}")

    claim = claims_service.submit_claim(
        member_id=data["member_id"],
        category=data["category"],
        amount=Decimal(str(data["amount_claimed"])),
        description=data.get("description", ""),
    )
    return jsonify(claim.to_dict()), 201


@bp.get("/<int:claim_id>")
def get_claim(claim_id):
    claim = Claim.query.get_or_404(claim_id)
    return jsonify(claim.to_dict())


@bp.patch("/<int:claim_id>/approve")
def approve_claim(claim_id):
    try:
        claim = claims_service.approve_claim(claim_id)
    except ValueError as e:
        abort(400, str(e))
    return jsonify(claim.to_dict())


@bp.patch("/<int:claim_id>/reject")
def reject_claim(claim_id):
    data = request.get_json() or {}
    reason = data.get("reason", "")
    try:
        claim = claims_service.reject_claim(claim_id, reason)
    except ValueError as e:
        abort(400, str(e))
    return jsonify(claim.to_dict())


@bp.patch("/<int:claim_id>/reimburse")
def reimburse_claim(claim_id):
    try:
        claim = claims_service.reimburse_claim(claim_id)
    except ValueError as e:
        abort(400, str(e))
    return jsonify(claim.to_dict())
