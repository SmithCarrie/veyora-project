"""Tests for role-based administrator access."""

from veyora.extensions import db
from veyora.models import User


def register_and_login(client, username, email):
    """Register a user and return their JWT."""

    password = "SecurePass123!"

    registration = client.post(
        "/register",
        json={
            "username": username,
            "email": email,
            "password": password
        }
    )

    assert registration.status_code == 201

    login = client.post(
        "/login",
        json={
            "email": email,
            "password": password
        }
    )

    assert login.status_code == 200

    return login.get_json()["access_token"]


def test_admin_endpoint_without_token(client):
    """Requests without authentication must return 401."""

    response = client.get("/admin/status")

    assert response.status_code == 401
    assert response.get_json()["code"] == "UNAUTHORIZED"


def test_admin_endpoint_with_regular_user(client):
    """Authenticated regular users must receive 403."""

    token = register_and_login(
        client,
        "regularuser",
        "regular@example.com"
    )

    response = client.get(
        "/admin/status",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.get_json()["code"] == "FORBIDDEN"


def test_admin_endpoint_with_admin_user(client, app):
    """Authenticated administrators must receive 200."""

    token = register_and_login(
        client,
        "adminuser",
        "admin@example.com"
    )

    # Assign admin role directly in the isolated test database.
    with app.app_context():
        user = User.query.filter_by(email="admin@example.com").first()

        assert user is not None

        user.role = "admin"
        db.session.commit()

    response = client.get(
        "/admin/status",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.get_json()["message"] == "Administrator access granted"


def test_admin_access_revoked_after_role_change(client, app):
    """Removing admin privileges must immediately block access."""

    token = register_and_login(
        client,
        "revokedadmin",
        "revokedadmin@example.com"
    )

    # Promote the user to administrator.
    with app.app_context():
        user = User.query.filter_by(
            email="revokedadmin@example.com"
        ).first()

        assert user is not None

        user.role = "admin"
        db.session.commit()

    # Confirm administrator access works.
    response = client.get(
        "/admin/status",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    # Remove administrator privileges.
    with app.app_context():
        user = User.query.filter_by(
            email="revokedadmin@example.com"
        ).first()

        user.role = "user"
        db.session.commit()

    # Reuse the SAME JWT after revocation.
    response = client.get(
        "/admin/status",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.get_json() == {
        "code": "FORBIDDEN",
        "message": "Administrator access required"
    }
