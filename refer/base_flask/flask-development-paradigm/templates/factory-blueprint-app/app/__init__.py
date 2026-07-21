# templates/factory-blueprint-app/app/__init__.py
"""Application factory for Flask application."""
import os
from flask import Flask


def create_app(test_config=None):
    """Create and configure the Flask application.

    Args:
        test_config: Optional dict of config overrides for testing.

    Returns:
        Configured Flask application instance.
    """
    # ── 1. Create the Flask instance ────────────────────
    app = Flask(__name__, instance_relative_config=True)

    # ── 2. Load default configuration ───────────────────
    from app.config import config_by_name
    env = os.environ.get('FLASK_ENV', 'production')
    app.config.from_object(config_by_name[env])

    # ── 3. Override with instance config ────────────────
    app.config.from_pyfile('config.py', silent=True)

    # ── 4. Override with test config ────────────────────
    if test_config is not None:
        app.config.from_mapping(test_config)

    # ── 5. Load environment variables ───────────────────
    app.config.from_prefixed_env()

    # ── 6. Ensure instance folder exists ────────────────
    os.makedirs(app.instance_path, exist_ok=True)

    # ── 7. Initialize extensions ────────────────────────
    from app.extensions import cache
    cache.init_app(app)

    # ── 8. Register blueprints ──────────────────────────
    from app.blueprints.health import health_bp
    app.register_blueprint(health_bp)

    # ── 9. Register error handlers ──────────────────────
    from app.errors import register_error_handlers
    register_error_handlers(app)

    # ── 10. Register security ───────────────────────────
    from app.security import register_security
    register_security(app)

    # ── 11. Register CLI commands ───────────────────────
    from app.cli import register_commands
    register_commands(app)

    # ── 12. Return the application ──────────────────────
    return app
