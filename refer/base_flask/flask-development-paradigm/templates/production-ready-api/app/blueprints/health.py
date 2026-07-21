# templates/production-ready-api/app/blueprints/health.py
"""Health check blueprint — liveness, readiness, and basic health."""
from flask import Blueprint
from app.responses import success_response, error_response
from app.services.example_service import ItemService

health_bp = Blueprint('health', __name__, url_prefix='/health')


@health_bp.route('/')
def health():
    """GET /health — Basic health check.
    The load balancer pings this to verify the process is running.
    """
    return success_response(
        data={'status': 'ok', 'service': 'production-flask-api'},
        message='Service is healthy',
    )


@health_bp.route('/ready')
def ready():
    """GET /health/ready — Readiness check.
    Verifies that all critical dependencies are available.
    Returns 503 if not ready to accept traffic.
    """
    # Check any critical dependencies here
    # Example: database connectivity, cache availability, etc.
    checks = {
        'database': True,  # Replace with real check: try db.session.execute('SELECT 1')
        'cache': True,     # Replace with real check: try cache.ping()
    }

    all_healthy = all(checks.values())
    if all_healthy:
        return success_response(
            data={'status': 'ready', 'checks': checks},
            message='All dependencies healthy',
        )
    else:
        return error_response(
            message='Some dependencies are unhealthy',
            status_code=503,
            error_code='service_unavailable',
            details={'checks': checks},
        )


@health_bp.route('/live')
def live():
    """GET /health/live — Liveness check.
    Verifies the application hasn't crashed or deadlocked.
    Returns 200 as long as the process is alive.
    """
    # Simple — if this returns, the app is alive
    return success_response(
        data={'status': 'alive'},
        message='Application is alive',
    )
