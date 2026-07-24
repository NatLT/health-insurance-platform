from datetime import datetime
from flask import Blueprint, request, jsonify, abort
from app import db
from app.models.member import Member
from app.models.company import Company

bp = Blueprint("members", __name__)


@bp.post("/")
def create_member():
    data = request.get_json()
    required = ["company_id", "first_name", "last_name", "email"]
    if missing := [f for f in required if not data.get(f)]:
        abort(400, f"Missing fields: {', '.join(missing)}")

    Company.query.get_or_404(data["company_id"])

    joined_at = (
        datetime.fromisoformat(data["joined_at"])
        if data.get("joined_at")
        else datetime.utcnow()
    )

    member = Member(
        company_id=data["company_id"],
        first_name=data["first_name"],
        last_name=data["last_name"],
        email=data["email"],
        date_of_birth=(
            datetime.fromisoformat(data["date_of_birth"]).date()
            if data.get("date_of_birth")
            else None
        ),
        joined_at=joined_at,
    )
    db.session.add(member)
    db.session.commit()
    return jsonify(member.to_dict()), 201


@bp.get("/<int:member_id>")
def get_member(member_id):
    member = Member.query.get_or_404(member_id)
    return jsonify(member.to_dict())


@bp.patch("/<int:member_id>/offboard")
def offboard_member(member_id):
    """Mark a member as having left the company (triggers pro-rata on next invoice)."""
    member = Member.query.get_or_404(member_id)
    if member.left_at:
        abort(400, "Member has already left")

    data = request.get_json() or {}
    left_at = (
        datetime.fromisoformat(data["left_at"])
        if data.get("left_at")
        else datetime.utcnow()
    )
    member.left_at = left_at
    db.session.commit()
    return jsonify(member.to_dict())


@bp.get("/<int:member_id>/claims")
def list_member_claims(member_id):
    Member.query.get_or_404(member_id)
    from app.models.claim import Claim
    claims = Claim.query.filter_by(member_id=member_id).order_by(Claim.submitted_at.desc()).all()
    return jsonify([c.to_dict() for c in claims])
