# templates/factory-blueprint-app/app/blueprints/health.py
"""Health check blueprint."""
from flask import Blueprint, jsonify
from app.services.health_service import get_health_status

health_bp = Blueprint('health', __name__, url_prefix='/health')


@health_bp.route('/')
def health():
    """GET /health — Basic health check."""
    status = get_health_status()
    return jsonify(status)
