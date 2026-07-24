from datetime import datetime
from app import db


class Invoice(db.Model):
    __tablename__ = "invoices"

    id = db.Column(db.Integer, primary_key=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey("subscriptions.id"), nullable=False)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="pending")
    # pending | paid | failed | void
    issued_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_at = db.Column(db.DateTime, nullable=True)
    paid_at = db.Column(db.DateTime, nullable=True)

    subscription = db.relationship("Subscription", back_populates="invoices")
    company = db.relationship("Company", back_populates="invoices")
    line_items = db.relationship(
        "InvoiceLineItem", back_populates="invoice", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "subscription_id": self.subscription_id,
            "company_id": self.company_id,
            "company_name": self.company.name,
            "amount": float(self.amount),
            "period_start": self.period_start.isoformat(),
            "period_end": self.period_end.isoformat(),
            "status": self.status,
            "issued_at": self.issued_at.isoformat(),
            "due_at": self.due_at.isoformat() if self.due_at else None,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
            "line_items": [li.to_dict() for li in self.line_items],
        }


class InvoiceLineItem(db.Model):
    __tablename__ = "invoice_line_items"

    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey("invoices.id"), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=True)
    description = db.Column(db.String(255), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    prorate_factor = db.Column(db.Numeric(10, 6), default=1)  # 1.0 = full period
    amount = db.Column(db.Numeric(10, 2), nullable=False)

    invoice = db.relationship("Invoice", back_populates="line_items")

    def to_dict(self):
        return {
            "id": self.id,
            "member_id": self.member_id,
            "description": self.description,
            "quantity": self.quantity,
            "unit_price": float(self.unit_price),
            "prorate_factor": float(self.prorate_factor),
            "amount": float(self.amount),
        }
