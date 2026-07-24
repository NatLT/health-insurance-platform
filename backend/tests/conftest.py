import pytest
from datetime import date, datetime
from app import create_app, db as _db
from app.models import Company, Plan, Member, Subscription


@pytest.fixture(scope="session")
def app():
    app = create_app({"DATABASE_URL": "sqlite:///:memory:", "TESTING": True})
    with app.app_context():
        _db.create_all()
        _seed_data()
        yield app
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    return _db


def _seed_data():
    plan_essential = Plan(
        name="Essential",
        price_per_member=30.00,
        coverage_general=70,
        coverage_specialist=70,
        coverage_dental=40,
        coverage_optical=40,
        coverage_pharmacy=60,
    )
    plan_premium = Plan(
        name="Premium",
        price_per_member=60.00,
        coverage_general=100,
        coverage_specialist=100,
        coverage_dental=80,
        coverage_optical=80,
        coverage_pharmacy=90,
    )
    _db.session.add_all([plan_essential, plan_premium])
    _db.session.flush()

    company = Company(name="Acme Corp", siret="12345678901234", email="rh@acme.fr")
    _db.session.add(company)
    _db.session.flush()

    sub = Subscription(
        company_id=company.id,
        plan_id=plan_essential.id,
        start_date=date(2026, 1, 1),
        status="active",
    )
    _db.session.add(sub)
    _db.session.flush()

    # Full-month member
    member_full = Member(
        company_id=company.id,
        first_name="Alice",
        last_name="Dupont",
        email="alice@acme.fr",
        joined_at=datetime(2026, 1, 1),
    )
    # Mid-month joiner: joined on Jan 16 → 16 active days out of 31
    member_mid = Member(
        company_id=company.id,
        first_name="Bob",
        last_name="Martin",
        email="bob@acme.fr",
        joined_at=datetime(2026, 1, 16),
    )
    # Early leaver: left on Jan 10 → 10 active days out of 31
    member_early = Member(
        company_id=company.id,
        first_name="Carol",
        last_name="Leroy",
        email="carol@acme.fr",
        joined_at=datetime(2026, 1, 1),
        left_at=datetime(2026, 1, 10),
    )
    _db.session.add_all([member_full, member_mid, member_early])
    _db.session.commit()
