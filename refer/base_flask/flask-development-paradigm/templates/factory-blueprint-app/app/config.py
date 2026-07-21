# templates/factory-blueprint-app/app/config.py
"""Application configuration classes."""
import os


class Config:
    """Base configuration with secure defaults."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-me')
    DEBUG = False
    TESTING = False

    # Session security
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # Request limits
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

    # Cache (demo extension)
    CACHE_BACKEND = 'memory'
    CACHE_TIMEOUT = 300


class DevelopmentConfig(Config):
    """Development overrides."""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'dev-secret-key-change-me'


class TestingConfig(Config):
    """Testing overrides."""
    TESTING = True
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = 'test-secret-key'


class ProductionConfig(Config):
    """Production inherits all secure defaults from Config."""
    pass


config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}
