from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

db = SQLAlchemy()
migrate = Migrate()


def create_app(config=None):
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        config.get("DATABASE_URL") if config
        else __import__("os").getenv("DATABASE_URL", "postgresql://alan:alan@localhost:5432/insurance")
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["TESTING"] = config.get("TESTING", False) if config else False

    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)

    from app.routes.companies import bp as companies_bp
    from app.routes.plans import bp as plans_bp
    from app.routes.members import bp as members_bp
    from app.routes.subscriptions import bp as subscriptions_bp
    from app.routes.invoices import bp as invoices_bp
    from app.routes.claims import bp as claims_bp

    app.register_blueprint(companies_bp, url_prefix="/api/companies")
    app.register_blueprint(plans_bp, url_prefix="/api/plans")
    app.register_blueprint(members_bp, url_prefix="/api/members")
    app.register_blueprint(subscriptions_bp, url_prefix="/api/subscriptions")
    app.register_blueprint(invoices_bp, url_prefix="/api/invoices")
    app.register_blueprint(claims_bp, url_prefix="/api/claims")

    # ── Centralized error handlers ────────────────────────────────────

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        """Return JSON instead of HTML for all HTTP errors (400, 404, 405…)."""
        return jsonify(error=e.description, status=e.code), e.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        """Catch-all: log and return a generic 500 JSON response."""
        app.logger.exception("Unhandled exception: %s", e)
        return jsonify(error="Internal server error"), 500

    return app
