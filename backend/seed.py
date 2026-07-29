"""
Seed script — run once after `flask db upgrade`:
    python seed.py
"""

from datetime import date, datetime
from app import create_app, db
from app.models import Company, Plan, Member, Subscription

app = create_app()

with app.app_context():
    db.create_all()

    # Bail out early if already seeded (idempotent)
    if Company.query.first():
        print("⚠ Données déjà présentes — seed ignoré.")
        exit(0)

    # Plans
    essential = Plan(name="Essential", price_per_member=30.00, description="Couverture de base",
                     coverage_general=70, coverage_specialist=70, coverage_dental=40,
                     coverage_optical=40, coverage_pharmacy=60)
    advanced = Plan(name="Advanced", price_per_member=50.00, description="Couverture intermédiaire",
                    coverage_general=80, coverage_specialist=90, coverage_dental=60,
                    coverage_optical=60, coverage_pharmacy=75)
    premium = Plan(name="Premium", price_per_member=75.00, description="Couverture maximale",
                   coverage_general=100, coverage_specialist=100, coverage_dental=80,
                   coverage_optical=80, coverage_pharmacy=90)
    db.session.add_all([essential, advanced, premium])
    db.session.flush()

    # Companies
    acme = Company(name="Acme Corp", siret="12345678901234", email="rh@acme.fr")
    beta = Company(name="Beta SAS", siret="98765432109876", email="rh@beta.fr")
    db.session.add_all([acme, beta])
    db.session.flush()

    # Subscriptions
    sub_acme = Subscription(company_id=acme.id, plan_id=advanced.id,
                            start_date=date(2026, 1, 1), status="active")
    sub_beta = Subscription(company_id=beta.id, plan_id=essential.id,
                            start_date=date(2026, 3, 1), status="active")
    db.session.add_all([sub_acme, sub_beta])
    db.session.flush()

    # Members — Acme (some with pro-rata scenarios)
    db.session.add_all([
        Member(company_id=acme.id, first_name="Alice", last_name="Dupont",
               email="alice@acme.fr", joined_at=datetime(2026, 1, 1)),
        Member(company_id=acme.id, first_name="Bob", last_name="Martin",
               email="bob@acme.fr", joined_at=datetime(2026, 1, 16)),  # mid-month joiner
        Member(company_id=acme.id, first_name="Carol", last_name="Leroy",
               email="carol@acme.fr", joined_at=datetime(2026, 1, 1),
               left_at=datetime(2026, 4, 15)),  # left mid-month
        Member(company_id=acme.id, first_name="David", last_name="Bernard",
               email="david@acme.fr", joined_at=datetime(2026, 2, 1)),
    ])

    # Members — Beta
    db.session.add_all([
        Member(company_id=beta.id, first_name="Eve", last_name="Moreau",
               email="eve@beta.fr", joined_at=datetime(2026, 3, 1)),
        Member(company_id=beta.id, first_name="Frank", last_name="Simon",
               email="frank@beta.fr", joined_at=datetime(2026, 3, 10)),
    ])

    db.session.commit()
    print("✓ Seed terminé — 2 entreprises, 3 plans, 6 membres")
