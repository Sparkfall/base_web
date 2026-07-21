# templates/production-ready-api/app/config.py
"""Application configuration classes."""
import os
from datetime import timedelta


class Config:
    """Base configuration — secure defaults for all environments."""

    # ── Core Security ────────────────────────────────────
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-me')
    SECRET_KEY_FALLBACKS = []

    # ── Environment ──────────────────────────────────────
    DEBUG = False
    TESTING = False

    # ── Session Cookie ───────────────────────────────────
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=31)

    # ── Host Validation ──────────────────────────────────
    TRUSTED_HOSTS = []

    # ── Request Limits ───────────────────────────────────
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    MAX_FORM_MEMORY_SIZE = 500_000
    MAX_FORM_PARTS = 1_000

    # ── Logging ──────────────────────────────────────────
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')

    # ── Optional Services ────────────────────────────────
    SENTRY_DSN = os.environ.get('SENTRY_DSN')
    DATABASE_URL = os.environ.get('DATABASE_URL')
    REDIS_URL = os.environ.get('REDIS_URL')


class DevelopmentConfig(Config):
    """Development overrides."""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'dev-secret-key-change-me'
    LOG_LEVEL = 'DEBUG'


class TestingConfig(Config):
    """Testing overrides."""
    TESTING = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'test-secret-key'
    # No limits in tests
    MAX_CONTENT_LENGTH = None


class ProductionConfig(Config):
    """Production configuration. Inherits all secure defaults."""
    pass


config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}
