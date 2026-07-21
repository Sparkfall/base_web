# templates/factory-blueprint-app/app/extensions.py
"""Extension instances. Created at module level, initialized in the factory."""


class Cache:
    """Simple pseudo-cache demonstrating the extension init_app pattern.

    In a real application, this would be replaced with Flask-Caching,
    Redis client, or another real extension. The pattern is identical:
      1. Create the object at module level (no app binding)
      2. Call obj.init_app(app) inside the factory
    """
    def __init__(self, app=None):
        self._store = {}
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Initialize the cache with the Flask application."""
        self._timeout = app.config.get('CACHE_TIMEOUT', 300)
        backend = app.config.get('CACHE_BACKEND', 'memory')
        app.logger.info('Cache initialized: backend=%s, timeout=%ds', backend, self._timeout)
        # Register teardown to clean up
        app.teardown_appcontext(self._clear_context)

    def get(self, key):
        """Get a cached value."""
        return self._store.get(key)

    def set(self, key, value):
        """Set a cached value."""
        self._store[key] = value

    def _clear_context(self, exception=None):
        """Called at the end of each request context."""
        pass  # In-memory cache persists across requests


# Module-level instance — NOT bound to any specific app
cache = Cache()
