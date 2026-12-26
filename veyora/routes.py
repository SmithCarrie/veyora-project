"""Veyora API routes."""

from flask import Blueprint, jsonify

main_bp = Blueprint("main", __name__)


@main_bp.route("/health", methods=["GET"])
def health():
    """Return the application's health status."""

    return jsonify({
        "status": "ok",
        "application": "Veyora"
    }), 200