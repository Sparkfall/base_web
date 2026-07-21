# examples/app_factory_example.py
"""Complete Flask application factory example — Flask 3.1.x, Python 3.10+."""
import os
import secrets
import logging
from flask import Flask, jsonify, current_app

# ── Pseudo Extension (demonstrates the init_app pattern) ────
class Cache:
    """Minimal cache extension — shows the extension init_app pattern."""
    def __init__(self, app=None):
        self._config = {}
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self._config['backend'] = app.config.get('CACHE_BACKEND', 'memory')
        self._config['timeout'] = app.config.get('CACHE_TIMEOUT', 300)
        app.extensions['cache'] = self

    def get(self, key):
        return f"[{self._config['backend']}] cached:{key}"

cache = Cache()

# ── Configuration Classes ────────────────────────────────────
class BaseConfig:
    SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_hex(32))
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    CACHE_BACKEND = 'memory'
    CACHE_TIMEOUT = 300
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'dev-key-not-for-production'

class TestingConfig(BaseConfig):
    TESTING = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'test-key'

class ProductionConfig(BaseConfig):
    pass  # Inherits all secure defaults

config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}

# ── Application Factory ──────────────────────────────────────
def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True)

    # 1. Load configuration
    env = os.environ.get('FLASK_ENV', 'production')
    app.config.from_object(config_by_name[env])
    app.config.from_pyfile('config.py', silent=True)
    if test_config is not None:
        app.config.from_mapping(test_config)
    app.config.from_prefixed_env()
    os.makedirs(app.instance_path, exist_ok=True)

    # 2. Initialize extensions
    from app.extensions import db
    # db.init_app(app)  -- uncomment when using a real DB
    cache.init_app(app)

    # 3. Register blueprints
    from app.blueprints.health import health_bp
    app.register_blueprint(health_bp)

    # 4. Register error handlers
    from app.errors import register_error_handlers
    register_error_handlers(app)

    # 5. Register security headers
    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['Content-Security-Policy'] = "default-src 'self'"
        if not app.debug:
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

    # 6. Register CLI commands
    import click
    @app.cli.command('hello')
    @click.option('--name', default='World')
    def hello_command(name):
        """Say hello."""
        click.echo(f'Hello, {name}!')

    # 7. Configure logging
    if not app.debug:
        logging.basicConfig(
            level=getattr(logging, app.config.get('LOG_LEVEL', 'INFO')),
            format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        )

    return app
