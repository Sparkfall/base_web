# templates/factory-blueprint-app/app/services/health_service.py
"""Health check service — business logic separated from views."""
import time
from flask import current_app


_start_time = time.time()


def get_health_status():
    """Return the current health status of the application.

    Returns:
        dict with status, service name, version, and uptime.
    """
    uptime_seconds = int(time.time() - _start_time)
    return {
        'status': 'ok',
        'service': current_app.name,
        'version': '1.0.0',
        'uptime_seconds': uptime_seconds,
    }
