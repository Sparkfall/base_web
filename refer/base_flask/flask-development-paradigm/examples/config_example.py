# examples/config_example.py
"""Configuration pattern example — Flask 3.1.x, Python 3.10+."""
import os
import secrets
from datetime import timedelta


class Config:
    """Base configuration with secure defaults shared by all environments."""

    # ── Core Security ────────────────────────────────────
    SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_hex(32))
    SECRET_KEY_FALLBACKS = []  # Flask 3.1+ key rotation support

    # ── Environment Flags ─────────────────────────────────
    DEBUG = False
    TESTING = False

    # ── Session Cookie Security ───────────────────────────
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_NAME = 'session'
    PERMANENT_SESSION_LIFETIME = timedelta(days=31)
    SESSION_COOKIE_PARTITIONED = False

    # ── Host Validation ───────────────────────────────────
    # Example: TRUSTED_HOSTS = os.environ.get('TRUSTED_HOSTS', '').split(',')
    TRUSTED_HOSTS = []

    # ── Request Limits ────────────────────────────────────
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024   # 16 MB
    MAX_FORM_MEMORY_SIZE = 500_000           # 500 KB
    MAX_FORM_PARTS = 1_000                   # 1000 fields

    # ── Database ─────────────────────────────────────────
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///app.db')

    # ── Logging ──────────────────────────────────────────
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')


class DevelopmentConfig(Config):
    """Local development overrides."""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'dev-secret-key-change-me'
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///dev.db')
    LOG_LEVEL = 'DEBUG'


class TestingConfig(Config):
    """Automated test overrides."""
    TESTING = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'test-secret-key'
    DATABASE_URL = 'sqlite:///:memory:'
    MAX_CONTENT_LENGTH = None  # No limits in tests
    # Prevents CSRF checks from interfering
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Production configuration. Inherits all secure defaults from Config."""

    @property
    def SECRET_KEY(self):
        """Require SECRET_KEY from environment in production."""
        key = os.environ.get('SECRET_KEY')
        if not key:
            raise RuntimeError('SECRET_KEY environment variable is required in production')
        # Ensure it's not the dev default
        if key == 'dev-secret-key-change-me':
            raise RuntimeError('Development SECRET_KEY must not be used in production')
        return key

    TRUSTED_HOSTS = os.environ.get('TRUSTED_HOSTS', '').split(',')


# ── Environment Selection ───────────────────────────────────
config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}


# ── Usage (in app factory) ───────────────────────────────────
# import os
# env = os.environ.get('FLASK_ENV', 'production')
# app.config.from_object(config_by_name[env])
