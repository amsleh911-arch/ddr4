"""Application factory for the Najran University Smart Employment Platform."""
import os

from flask import Flask, render_template

from .config import Config
from .extensions import db, login_manager, migrate


def create_app(config_object: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Initialise extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Import models so they are registered with SQLAlchemy
    from . import models  # noqa: F401

    # Register blueprints
    from .blueprints.main.routes import main_bp
    from .blueprints.auth.routes import auth_bp
    from .blueprints.graduates.routes import graduates_bp
    from .blueprints.companies.routes import companies_bp
    from .blueprints.admin.routes import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(graduates_bp, url_prefix="/graduate")
    app.register_blueprint(companies_bp, url_prefix="/company")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    register_error_handlers(app)
    register_cli(app)
    register_context(app)

    return app


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("errors/500.html"), 500


def register_context(app: Flask) -> None:
    from datetime import datetime

    from .models import ApplicationStatus

    @app.context_processor
    def inject_globals():
        return {
            "ApplicationStatus": ApplicationStatus,
            "current_year": datetime.utcnow().year,
        }


def register_cli(app: Flask) -> None:
    from .seed import seed_database

    @app.cli.command("init-db")
    def init_db():
        """Create all database tables."""
        db.create_all()
        print("Database tables created.")

    @app.cli.command("seed")
    def seed():
        """Populate the database with demo data."""
        seed_database(app)
        print("Database seeded with demo data.")
