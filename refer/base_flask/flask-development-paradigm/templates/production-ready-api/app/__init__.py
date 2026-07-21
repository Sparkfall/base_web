# templates/production-ready-api/app/__init__.py
"""Production-ready Flask application factory."""
import os
from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix


def create_app(test_config=None):
    """Create and configure the Flask application.

    Args:
        test_config: Optional dict for test configuration overrides.

    Returns:
        Configured Flask application.
    """
    # ── 1. Create Flask instance ─────────────────────────
    app = Flask(__name__, instance_relative_config=True)

    # ── 2. Load configuration ────────────────────────────
    from app.config import config_by_name
    env = os.environ.get('FLASK_ENV', 'production')
    app.config.from_object(config_by_name[env])
    app.config.from_pyfile('config.py', silent=True)

    if test_config is not None:
        app.config.from_mapping(test_config)

    app.config.from_prefixed_env()

    # ── 3. Ensure instance folder exists ─────────────────
    os.makedirs(app.instance_path, exist_ok=True)

    # ── 4. Configure logging ─────────────────────────────
    from app.logging_config import configure_logging
    configure_logging(app)

    # ── 5. Initialize extensions ─────────────────────────
    from app.extensions import cache
    cache.init_app(app)

    # ── 6. ProxyFix (trust first reverse proxy) ──────────
    if not app.debug and not app.testing:
        app.wsgi_app = ProxyFix(
            app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1
        )

    # ── 7. Register blueprints ───────────────────────────
    from app.blueprints.health import health_bp
    app.register_blueprint(health_bp)

    from app.blueprints.api_v1 import api_v1_bp
    app.register_blueprint(api_v1_bp)

    # ── 8. Register error handlers ───────────────────────
    from app.errors import register_error_handlers
    register_error_handlers(app)

    # ── 9. Register security ─────────────────────────────
    from app.security import register_security
    register_security(app)

    # ── 10. Sentry (optional) ────────────────────────────
    sentry_dsn = app.config.get('SENTRY_DSN')
    if sentry_dsn:
        try:
            import sentry_sdk
            from sentry_sdk.integrations.flask import FlaskIntegration
            sentry_sdk.init(
                dsn=sentry_dsn,
                integrations=[FlaskIntegration()],
                traces_sample_rate=0.1,
                environment=env,
            )
            app.logger.info('Sentry initialized')
        except ImportError:
            app.logger.warning(
                'SENTRY_DSN is set but sentry-sdk is not installed. '
                'Install with: pip install sentry-sdk[flask]'
            )

    # ── 11. Return the application ───────────────────────
    return app
