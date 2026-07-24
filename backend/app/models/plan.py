from app import db


class Plan(db.Model):
    __tablename__ = "plans"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)  # Essential, Advanced, Premium
    description = db.Column(db.Text)
    price_per_member = db.Column(db.Numeric(10, 2), nullable=False)  # monthly price €
    currency = db.Column(db.String(3), default="EUR")
    # Coverage rates (percentage reimbursed)
    coverage_general = db.Column(db.Numeric(5, 2), default=70)   # médecin généraliste
    coverage_specialist = db.Column(db.Numeric(5, 2), default=80) # spécialiste
    coverage_dental = db.Column(db.Numeric(5, 2), default=50)    # dentaire
    coverage_optical = db.Column(db.Numeric(5, 2), default=60)   # optique
    coverage_pharmacy = db.Column(db.Numeric(5, 2), default=65)  # pharmacie

    subscriptions = db.relationship("Subscription", back_populates="plan")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price_per_member": float(self.price_per_member),
            "currency": self.currency,
            "coverage": {
                "general": float(self.coverage_general),
                "specialist": float(self.coverage_specialist),
                "dental": float(self.coverage_dental),
                "optical": float(self.coverage_optical),
                "pharmacy": float(self.coverage_pharmacy),
            },
        }
