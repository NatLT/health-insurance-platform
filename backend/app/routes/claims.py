from decimal import Decimal
from flask import Blueprint, request, jsonify, abort
from app.models.claim import Claim, CLAIM_CATEGORIES
from app.services.claims import claims_service

bp = Blueprint("claims", __name__)


VALID_STATUSES = {"pending", "approved", "rejected", "reimbursed"}


@bp.get("/")
def list_claims():
    """
    List claims with optional filters and pagination.

    Query params:
      status      — filter by status
      member_id   — filter by member
      category    — filter by category
      page        — page number (default: 1)
      per_page    — items per page (default: 20, max: 100)
    """
    status = request.args.get("status")
    member_id = request.args.get("member_id", type=int)
    category = request.args.get("category")
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)

    if status and status not in VALID_STATUSES:
        abort(400, f"Invalid status. Must be one of: {', '.join(VALID_STATUSES)}")
    if category and category not in CLAIM_CATEGORIES:
        abort(400, f"Invalid category. Must be one of: {', '.join(CLAIM_CATEGORIES)}")

    query = Claim.query.order_by(Claim.submitted_at.desc())
    if status:
        query = query.filter_by(status=status)
    if member_id:
        query = query.filter_by(member_id=member_id)
    if category:
        query = query.filter_by(category=category)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "items": [c.to_dict() for c in pagination.items],
        "total": pagination.total,
        "page": pagination.page,
        "per_page": per_page,
        "pages": pagination.pages,
    })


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
