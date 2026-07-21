# templates/production-ready-api/app/extensions.py
"""Extension instances — created at module level, initialized in the factory.

Each extension follows the two-step init pattern:
  1. Create the object at module level (no app binding)
  2. Call obj.init_app(app) inside the factory

This allows one extension object to serve multiple app instances
(useful for testing) and prevents circular imports.
"""

class Cache:
    """Simple pseudo-cache demonstrating the extension pattern.

    Replace with Flask-Caching, Redis client, or other real extension
    following the exact same two-step pattern.
    """
    def __init__(self, app=None):
        self._store = {}
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self._timeout = app.config.get('CACHE_TIMEOUT', 300)
        backend = app.config.get('CACHE_BACKEND', 'memory')
        app.logger.info(
            'Cache extension initialized: backend=%s, timeout=%ds',
            backend, self._timeout,
        )

    def get(self, key):
        return self._store.get(key)

    def set(self, key, value):
        self._store[key] = value

    def delete(self, key):
        self._store.pop(key, None)


# Module-level instances — NOT bound to any specific app
cache = Cache()


# When using real extensions, the pattern is identical:
#
# from flask_sqlalchemy import SQLAlchemy
# from flask_migrate import Migrate
#
# db = SQLAlchemy()
# migrate = Migrate()
#
# Then in the factory:
#   db.init_app(app)
#   migrate.init_app(app, db)
