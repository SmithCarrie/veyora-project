"""Tests for authenticated profile management."""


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


def test_profile_read_returns_own_information(client):
    """Authenticated users should see only their own profile."""

    token = register_and_login(
        client,
        "profileuser",
        "profile@example.com"
    )

    response = client.get(
        "/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["username"] == "profileuser"
    assert data["email"] == "profile@example.com"
    assert "created_at" in data
    assert "password_hash" not in data


def test_profile_update_changes_own_information(client):
    """Authenticated users can update their own profile."""

    token = register_and_login(
        client,
        "originaluser",
        "original@example.com"
    )

    response = client.patch(
        "/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "username": "updateduser",
            "email": "updated@example.com"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["username"] == "updateduser"
    assert data["email"] == "updated@example.com"


def test_profile_update_rejects_sensitive_fields(client):
    """Users cannot modify protected account fields."""

    token = register_and_login(
        client,
        "secureuser",
        "secure@example.com"
    )

    response = client.patch(
        "/me",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "role": "admin"
        }
    )

    assert response.status_code == 400
    assert response.get_json()["code"] == "VALIDATION_ERROR"


def test_profile_update_requires_authentication(client):
    """Unauthenticated users cannot update profiles."""

    response = client.patch(
        "/me",
        json={"username": "unauthorized"}
    )

    assert response.status_code == 401

def test_profile_isolation_between_users(client):
    """Each authenticated user can access only their own profile."""

    token_a = register_and_login(
        client,
        "useralpha",
        "alpha@example.com"
    )

    token_b = register_and_login(
        client,
        "userbeta",
        "beta@example.com"
    )

    # User A reads their own profile.
    response_a = client.get(
        "/me",
        headers={"Authorization": f"Bearer {token_a}"}
    )

    assert response_a.status_code == 200
    assert response_a.get_json()["username"] == "useralpha"

    # User B reads their own profile.
    response_b = client.get(
        "/me",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response_b.status_code == 200
    assert response_b.get_json()["username"] == "userbeta"

    # User A attempts to target User B using a client-provided ID.
    user_b_id = response_b.get_json()["id"]

    response = client.patch(
        "/me",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "id": user_b_id,
            "username": "hackedbeta"
        }
    )

    # The request must be rejected.
    assert response.status_code == 400
    assert response.get_json()["code"] == "VALIDATION_ERROR"

    # Confirm User B's profile remains unchanged.
    response_b_after = client.get(
        "/me",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    assert response_b_after.status_code == 200
    assert response_b_after.get_json()["username"] == "userbeta"
