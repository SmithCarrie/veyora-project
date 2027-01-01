"""Veyora API routes."""

import re
from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, g, jsonify, request

from .auth import jwt_required

from sqlalchemy.exc import IntegrityError
from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)

from .extensions import db
from .models import User


main_bp = Blueprint("main", __name__)


def error_response(code, message, status):
    """Return a consistent JSON error response."""
    return jsonify({
        "code": code,
        "message": message
    }), status


@main_bp.route("/health", methods=["GET"])
def health():
    """Return the application's health status."""
    return jsonify({
        "status": "ok",
        "application": "Veyora"
    }), 200


@main_bp.route("/register", methods=["POST"])
def register():
    """Register a new Veyora user."""

    if not request.is_json:
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be JSON",
            400
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be a valid JSON object",
            400
        )

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    # Validate username.
    if not isinstance(username, str) or not username.strip():
        return error_response(
            "VALIDATION_ERROR",
            "Username is required",
            400
        )

    username = username.strip()

    if not 3 <= len(username) <= 80:
        return error_response(
            "VALIDATION_ERROR",
            "Username must contain between 3 and 80 characters",
            400
        )

    # Validate email.
    if not isinstance(email, str) or not email.strip():
        return error_response(
            "VALIDATION_ERROR",
            "Email is required",
            400
        )

    email = email.strip().lower()

    if len(email) > 254 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        return error_response(
            "VALIDATION_ERROR",
            "Enter a valid email address",
            400
        )

    # Validate password.
    if not isinstance(password, str) or not password:
        return error_response(
            "VALIDATION_ERROR",
            "Password is required",
            400
        )

    if len(password) < 8:
        return error_response(
            "VALIDATION_ERROR",
            "Password must contain at least 8 characters",
            400
        )

    # Check for existing username.
    if User.query.filter_by(username=username).first():
        return error_response(
            "USERNAME_TAKEN",
            "Username is already registered",
            409
        )

    # Check for existing email.
    if User.query.filter_by(email=email).first():
        return error_response(
            "EMAIL_TAKEN",
            "Email is already registered",
            409
        )

    # Hash the password before saving.
    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password)
    )

    try:
        db.session.add(user)
        db.session.commit()

    except IntegrityError:
        db.session.rollback()

        return error_response(
            "REGISTRATION_CONFLICT",
            "Username or email is already registered",
            409
        )

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 201


@main_bp.route("/login", methods=["POST"])
def login():
    """Authenticate a Veyora user."""

    if not request.is_json:
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be JSON",
            400
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be a valid JSON object",
            400
        )

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip():
        return error_response(
            "VALIDATION_ERROR",
            "Email is required",
            400
        )

    if not isinstance(password, str) or not password:
        return error_response(
            "VALIDATION_ERROR",
            "Password is required",
            400
        )

    email = email.strip().lower()

    # Find the user by email.
    user = User.query.filter_by(email=email).first()

    # Reject unknown users and incorrect passwords identically.
    if user is None or not check_password_hash(
        user.password_hash,
        password
    ):
        return error_response(
            "INVALID_CREDENTIALS",
            "Invalid email or password",
            401
        )

    # Calculate token expiration using UTC.
    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=current_app.config["JWT_LIFETIME_MINUTES"]
    )

    # Build JWT claims.
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": expiration,
    }

    # Sign the token using the configured secret.
    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify({
        "access_token": token,
        "token_type": "Bearer"
    }), 200


@main_bp.route("/me", methods=["GET"])
@jwt_required
def me():
    """Return the currently authenticated user's information."""

    user = db.session.get(User, g.user_id)

    if user is None:
        return error_response(
            "UNAUTHORIZED",
            "User no longer exists",
            401
        )

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 200


@main_bp.route("/me", methods=["PATCH"])
@jwt_required
def update_me():
    """Update the authenticated user's profile."""

    if not request.is_json:
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be JSON",
            400
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be a valid JSON object",
            400
        )

    allowed_fields = {"username", "email"}

    if not data or not set(data).issubset(allowed_fields):
        return error_response(
            "VALIDATION_ERROR",
            "Only username and email may be updated",
            400
        )

    user = db.session.get(User, g.user_id)

    if user is None:
        return error_response(
            "UNAUTHORIZED",
            "User no longer exists",
            401
        )

    # Validate username if provided.
    if "username" in data:
        username = data["username"]

        if not isinstance(username, str) or not username.strip():
            return error_response(
                "VALIDATION_ERROR",
                "Username is required",
                400
            )

        username = username.strip()

        if not 3 <= len(username) <= 80:
            return error_response(
                "VALIDATION_ERROR",
                "Username must contain between 3 and 80 characters",
                400
            )

        existing = User.query.filter_by(username=username).first()

        if existing is not None and existing.id != user.id:
            return error_response(
                "USERNAME_TAKEN",
                "Username is already registered",
                409
            )

        user.username = username

    # Validate email if provided.
    if "email" in data:
        email = data["email"]

        if not isinstance(email, str) or not email.strip():
            return error_response(
                "VALIDATION_ERROR",
                "Email is required",
                400
            )

        email = email.strip().lower()

        if len(email) > 254 or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):
            return error_response(
                "VALIDATION_ERROR",
                "Enter a valid email address",
                400
            )

        existing = User.query.filter_by(email=email).first()

        if existing is not None and existing.id != user.id:
            return error_response(
                "EMAIL_TAKEN",
                "Email is already registered",
                409
            )

        user.email = email

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()

        return error_response(
            "PROFILE_CONFLICT",
            "Username or email is already registered",
            409
        )

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 200


@main_bp.route("/admin/status", methods=["GET"])
@jwt_required
def admin_status():
    """Return admin status for authorized administrators."""

    user = db.session.get(User, g.user_id)

    if user is None:
        return error_response(
            "UNAUTHORIZED",
            "User no longer exists",
            401
        )

    if user.role != "admin":
        return error_response(
            "FORBIDDEN",
            "Administrator access required",
            403
        )

    return jsonify({
        "status": "ok",
        "message": "Administrator access granted"
    }), 200
