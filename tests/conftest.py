"""Shared pytest fixtures for Veyora."""

import pytest

from veyora import create_app
from veyora.extensions import db


@pytest.fixture
def app():
    """Create a Flask application configured for testing."""

    app = create_app("testing")

    with app.app_context():

        # Verify that testing mode is enabled.
        assert app.config["TESTING"] is True

        # Verify that we're using an in-memory SQLite database.
        assert db.engine.url.get_backend_name() == "sqlite"
        assert db.engine.url.database == ":memory:"

        # Create testing database tables.
        db.create_all()

        yield app

        # Clean up testing database.
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a Flask test client."""

    return app.test_client()


@pytest.fixture
def runner(app):
    """Create a Flask CLI test runner."""

    return app.test_cli_runner()