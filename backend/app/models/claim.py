from datetime import datetime
from app import db

CLAIM_CATEGORIES = ["general", "specialist", "dental", "optical", "pharmacy", "hospital"]


class Claim(db.Model):
    __tablename__ = "claims"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id"), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # see CLAIM_CATEGORIES
    description = db.Column(db.String(255))
    amount_claimed = db.Column(db.Numeric(10, 2), nullable=False)  # total amount of the act
    amount_reimbursed = db.Column(db.Numeric(10, 2), nullable=True)  # after coverage calculation
    status = db.Column(db.String(20), nullable=False, default="pending")
    # pending | approved | rejected | reimbursed
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime, nullable=True)
    reimbursed_at = db.Column(db.DateTime, nullable=True)
    rejection_reason = db.Column(db.String(255), nullable=True)

    member = db.relationship("Member", back_populates="claims")

    def to_dict(self):
        return {
            "id": self.id,
            "member_id": self.member_id,
            "member_name": f"{self.member.first_name} {self.member.last_name}",
            "company_id": self.member.company_id,
            "category": self.category,
            "description": self.description,
            "amount_claimed": float(self.amount_claimed),
            "amount_reimbursed": float(self.amount_reimbursed) if self.amount_reimbursed is not None else None,
            "status": self.status,
            "submitted_at": self.submitted_at.isoformat(),
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
            "reimbursed_at": self.reimbursed_at.isoformat() if self.reimbursed_at else None,
            "rejection_reason": self.rejection_reason,
        }
