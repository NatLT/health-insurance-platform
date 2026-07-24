from datetime import datetime
from app import db


class Subscription(db.Model):
    __tablename__ = "subscriptions"

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    plan_id = db.Column(db.Integer, db.ForeignKey("plans.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="active")
    # active | suspended | cancelled
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    billing_day = db.Column(db.Integer, default=1)  # day of month for invoice generation
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    company = db.relationship("Company", back_populates="subscriptions")
    plan = db.relationship("Plan", back_populates="subscriptions")
    invoices = db.relationship("Invoice", back_populates="subscription", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "company_id": self.company_id,
            "company_name": self.company.name,
            "plan_id": self.plan_id,
            "plan": self.plan.to_dict(),
            "status": self.status,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "billing_day": self.billing_day,
            "created_at": self.created_at.isoformat(),
        }
