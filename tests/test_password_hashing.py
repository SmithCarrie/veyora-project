"""Tests for Veyora password hashing and verification."""

import pytest

from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)

from veyora import create_app
from veyora.extensions import db
from veyora.models import User


@pytest.fixture
def app():
    """Create an isolated Flask application for testing."""

    app = create_app("testing")

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Provide a Flask test client."""
    return app.test_client()


def test_registration_stores_hashed_password(client, app):
    """Registration must never store a plaintext password."""

    response = client.post(
        "/register",
        json={
            "username": "testvegan",
            "email": "testvegan@example.com",
            "password": "SecurePass123!",
        },
    )

    assert response.status_code == 201

    with app.app_context():
        user = User.query.filter_by(username="testvegan").first()

        assert user is not None
        assert user.password_hash != "SecurePass123!"
        assert user.password_hash.startswith(("scrypt:", "pbkdf2:"))
        assert check_password_hash(
            user.password_hash,
            "SecurePass123!"
        )


def test_correct_password_returns_true():
    """Correct passwords must verify successfully."""

    password = "SecurePass123!"
    password_hash = generate_password_hash(password)

    assert check_password_hash(password_hash, password) is True


def test_wrong_password_returns_false():
    """Incorrect passwords must fail verification."""

    password_hash = generate_password_hash("SecurePass123!")

    assert check_password_hash(
        password_hash,
        "WrongPassword123!"
    ) is False


def test_registration_response_excludes_password(client):
    """Registration responses must never expose passwords."""

    response = client.post(
        "/register",
        json={
            "username": "safevegan",
            "email": "safevegan@example.com",
            "password": "SecurePass123!",
        },
    )

    assert response.status_code == 201

    data = response.get_json()

    assert "password" not in data
    assert "password_hash" not in data