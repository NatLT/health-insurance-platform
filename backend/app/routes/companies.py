from flask import Blueprint, request, jsonify, abort
from app import db
from app.models.company import Company

bp = Blueprint("companies", __name__)


@bp.get("/")
def list_companies():
    companies = Company.query.order_by(Company.name).all()
    return jsonify([c.to_dict() for c in companies])


@bp.post("/")
def create_company():
    data = request.get_json()
    required = ["name", "siret", "email"]
    if missing := [f for f in required if not data.get(f)]:
        abort(400, f"Missing fields: {', '.join(missing)}")

    company = Company(name=data["name"], siret=data["siret"], email=data["email"])
    db.session.add(company)
    db.session.commit()
    return jsonify(company.to_dict()), 201


@bp.get("/<int:company_id>")
def get_company(company_id):
    company = Company.query.get_or_404(company_id)
    return jsonify(company.to_dict())


@bp.get("/<int:company_id>/members")
def list_company_members(company_id):
    company = Company.query.get_or_404(company_id)
    members = company.members.order_by("last_name").all()
    return jsonify([m.to_dict() for m in members])


@bp.get("/<int:company_id>/invoices")
def list_company_invoices(company_id):
    Company.query.get_or_404(company_id)
    from app.models.invoice import Invoice
    invoices = Invoice.query.filter_by(company_id=company_id).order_by(Invoice.issued_at.desc()).all()
    return jsonify([i.to_dict() for i in invoices])
