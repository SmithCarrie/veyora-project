"""Veyora Flask application package."""

import os

from pathlib import Path

from dotenv import load_dotenv
from flask import Flask

from .config import config_by_name
from .extensions import db, migrate


def create_app(config_name=None):
    """Create and configure a Veyora Flask application."""

    # Load environment variables from the project root.
    project_root = Path(__file__).resolve().parent.parent
    load_dotenv(project_root / ".env")

    # Select configuration environment.
    if config_name is None:
        config_name = os.getenv("APP_ENV", "development")

    config_name = config_name.lower()

    if config_name not in config_by_name:
        raise ValueError(
            f"Unknown configuration: {config_name}"
        )

    app = Flask(__name__)

    # Apply selected configuration class.
    config_class = config_by_name[config_name]
    app.config.from_object(config_class)

    # Database configuration.
    database_url = os.getenv("DATABASE_URL")

    if config_name == "testing":
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    elif database_url:
        app.config["SQLALCHEMY_DATABASE_URI"] = database_url

    elif config_name == "development":
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///dev.db"

    else:
        raise RuntimeError(
            "DATABASE_URL must be configured in production."
        )

    # JWT configuration.
    if config_name == "testing":
        jwt_secret = "veyora-testing-only-jwt-secret-256-bit"
    else:
        jwt_secret = os.getenv("JWT_SECRET")

    if not jwt_secret and config_name == "production":
        raise RuntimeError(
            "JWT_SECRET must be configured in production."
        )

    app.config["JWT_SECRET_KEY"] = jwt_secret

    # Initialize extensions.
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so Flask-Migrate can detect them.
    from . import models

    # Register blueprints.
    from .routes import main_bp
    app.register_blueprint(main_bp)

    # Display active configuration.
    app.logger.info(
        "Veyora configuration: %s",
        config_class.__name__
    )

    return app
