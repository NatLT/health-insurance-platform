from datetime import datetime
from app import db


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    siret = db.Column(db.String(14), unique=True, nullable=False)
    email = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    members = db.relationship("Member", back_populates="company", lazy="dynamic")
    subscriptions = db.relationship("Subscription", back_populates="company", lazy="dynamic")
    invoices = db.relationship("Invoice", back_populates="company", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "siret": self.siret,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
            "member_count": self.members.filter_by(left_at=None).count(),
        }
