"""Tests for Veyora login authentication."""

import jwt

from datetime import datetime, timezone, timedelta
from veyora.models import User

def test_login_with_valid_credentials(client, app):
    """Valid credentials should authenticate successfully."""

    client.post(
        "/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "SecurePass123!",
        },
    )

    response = client.post(
        "/login",
        json={
            "email": "login@example.com",
            "password": "SecurePass123!",
        },
    )

    data = response.get_json()

    assert "access_token" in data
    assert data["token_type"] == "Bearer"


    # Decode the JWT without signature verification for inspection.
    payload = jwt.decode(
        data["access_token"],
        options={"verify_signature": False}
    )

    # Confirm the subject matches the registered user.
    user = User.query.filter_by(email="login@example.com").first()

    assert user is not None
    assert payload["sub"] == str(user.id)
    assert isinstance(payload["sub"], str)

    # Confirm the temporary role.
    assert payload["role"] == "user"

    # Confirm expiration is approximately 30 minutes from now.
    expiration = datetime.fromtimestamp(
        payload["exp"],
        tz=timezone.utc
    )

    expected_expiration = datetime.now(timezone.utc) + timedelta(
    minutes=app.config["JWT_LIFETIME_MINUTES"]
    )

    assert abs(
        (expiration - expected_expiration).total_seconds()
    ) < 10

    # Verify the JWT signature and expiration.
    verified_payload = jwt.decode(
        data["access_token"],
        app.config["JWT_SECRET_KEY"],
        algorithms=["HS256"]
    )

    assert verified_payload["sub"] == str(user.id)
    assert verified_payload["role"] == "user"
    assert response.status_code == 200

def test_login_with_wrong_password(client):
    """Incorrect passwords must be rejected."""

    client.post(
        "/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "SecurePass123!",
        },
    )

    response = client.post(
        "/login",
        json={
            "email": "login@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.get_json()["code"] == "INVALID_CREDENTIALS"


def test_login_with_unknown_email(client):
    """Unknown users must receive the same generic error."""

    response = client.post(
        "/login",
        json={
            "email": "unknown@example.com",
            "password": "SecurePass123!",
        },
    )

    assert response.status_code == 401
    assert response.get_json()["code"] == "INVALID_CREDENTIALS"

        # Register a user to test an incorrect password.
    registration = client.post(
        "/register",
        json={
            "username": "comparisonuser",
            "email": "comparison@example.com",
            "password": "SecurePass123!",
        },
    )

    assert registration.status_code == 201

    wrong_password_response = client.post(
        "/login",
        json={
            "email": "comparison@example.com",
            "password": "WrongPassword123!",
        },
    )

    # Both authentication failures must be indistinguishable
    # by HTTP status and JSON response.
    assert wrong_password_response.status_code == response.status_code
    assert wrong_password_response.get_json() == response.get_json()
    
    