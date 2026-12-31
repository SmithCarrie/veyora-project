"""JWT authentication helpers for Veyora."""

from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def jwt_required(view):
    """Require a valid JWT before executing a protected route."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")

        if not authorization.startswith("Bearer "):
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Missing or invalid authorization token"
            }), 401

        token = authorization.removeprefix("Bearer ").strip()

        if not token:
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Missing or invalid authorization token"
            }), 401

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"]
            )

            g.user_id = int(payload["sub"])

        except jwt.ExpiredSignatureError:
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Token has expired"
            }), 401

        except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
            return jsonify({
                "code": "UNAUTHORIZED",
                "message": "Missing or invalid authorization token"
            }), 401

        return view(*args, **kwargs)

    return wrapped_view
