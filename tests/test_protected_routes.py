"""Tests for JWT-protected Veyora routes."""

from datetime import datetime, timedelta, timezone


import jwt


def test_me_without_token(client):
    """Requests without a JWT must be rejected."""

    response = client.get("/me")

    assert response.status_code == 401
    assert response.get_json()["code"] == "UNAUTHORIZED"


def test_me_with_malformed_token(client):
    """Malformed JWTs must be rejected."""

    response = client.get(
        "/me",
        headers={"Authorization": "Bearer invalid.token"}
    )

    assert response.status_code == 401


def test_me_with_expired_token(client, app):
    """Expired JWTs must be rejected."""

    expired_token = jwt.encode(
        {
            "sub": "1",
            "role": "user",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1)
        },
        app.config["JWT_SECRET_KEY"],
        algorithm="HS256"
    )

    response = client.get(
        "/me",
        headers={"Authorization": f"Bearer {expired_token}"}
    )

    assert response.status_code == 401
    assert response.get_json() == {
    "code": "UNAUTHORIZED",
    "message": "Token has expired"
}


def test_me_with_valid_token(client):
    """A valid JWT should allow access to the protected route."""

    registration = client.post(
        "/register",
        json={
            "username": "protecteduser",
            "email": "protected@example.com",
            "password": "SecurePass123!"
        }
    )

    assert registration.status_code == 201

    login = client.post(
        "/login",
        json={
            "email": "protected@example.com",
            "password": "SecurePass123!"
        }
    )

    assert login.status_code == 200

    token = login.get_json()["access_token"]

    response = client.get(
        "/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.get_json()["username"] == "protecteduser"

def test_me_with_tampered_token(client):
    """A modified JWT signature must be rejected."""

    registration = client.post(
        "/register",
        json={
            "username": "tamperuser",
            "email": "tamper@example.com",
            "password": "SecurePass123!"
        }
    )

    assert registration.status_code == 201

    login = client.post(
        "/login",
        json={
            "email": "tamper@example.com",
            "password": "SecurePass123!"
        }
    )

    assert login.status_code == 200

    token = login.get_json()["access_token"]

    # Change one character in the JWT signature.
    header, payload, signature = token.split(".")

    replacement = "A" if signature[0] != "A" else "B"
    tampered_signature = replacement + signature[1:]

    tampered_token = f"{header}.{payload}.{tampered_signature}"

    response = client.get(
        "/me",
        headers={"Authorization": f"Bearer {tampered_token}"}
    )

    assert response.status_code == 401
    assert response.get_json() == {
    "code": "UNAUTHORIZED",
    "message": "Missing or invalid authorization token"
}
