# Flask Code Review Checklist

Use this checklist when reviewing Flask application code. Each unchecked item is a finding to address.

## Architecture

- [ ] Application uses `create_app()` factory function (not global `app = Flask(__name__)` at module level)
- [ ] Extensions defined at module level in `extensions.py`, initialized with `init_app(app)` in factory
- [ ] Blueprints organized by business domain, not technical layer
- [ ] Business logic in `services/`, not in view functions
- [ ] No circular imports (no `from app import app` in any submodule)
- [ ] `__init__.py` files contain factory or are empty -- no route definitions

## Configuration

- [ ] Configuration uses class hierarchy (`Config` -> `DevelopmentConfig`, `TestingConfig`, `ProductionConfig`)
- [ ] Environment selected via `FLASK_ENV` variable
- [ ] No hardcoded secrets (`SECRET_KEY`, database passwords, API keys)
- [ ] `DEBUG = False` in production config
- [ ] `instance/` folder properly used for deployment overrides
- [ ] Config loaded in correct order (defaults -> instance -> test -> env vars)

## Security

- [ ] `SECRET_KEY` from environment, not in code
- [ ] `SESSION_COOKIE_SECURE = True` in production
- [ ] `SESSION_COOKIE_HTTPONLY = True`
- [ ] `SESSION_COOKIE_SAMESITE = 'Lax'` (or `'Strict'`)
- [ ] `TRUSTED_HOSTS` configured in production
- [ ] `MAX_CONTENT_LENGTH` set (not `None`)
- [ ] Security headers on every response:
  - [ ] `X-Content-Type-Options: nosniff`
  - [ ] `X-Frame-Options: SAMEORIGIN`
  - [ ] `Referrer-Policy: strict-origin-when-cross-origin`
  - [ ] `Content-Security-Policy` configured
  - [ ] `Strict-Transport-Security` in production
- [ ] `ProxyFix` middleware used if behind reverse proxy
- [ ] CSRF protection in place for state-changing operations
- [ ] File uploads: size limited, types validated, `secure_filename()` used
- [ ] No sensitive data in log messages
- [ ] No `debug=True` in production code

## Route Design

- [ ] View functions are thin: parse request -> call service -> return response
- [ ] No ORM queries or raw SQL in view functions
- [ ] No complex business logic in view functions
- [ ] URL prefixes consistent (e.g., `/api/v1/users`, `/api/v1/products`)
- [ ] HTTP methods correctly used (GET for reads, POST for creates, PUT/PATCH for updates, DELETE for deletes)
- [ ] Appropriate status codes returned (201 for create, 204 for delete with no body, etc.)
- [ ] Redirects use `url_for()` not hardcoded paths

## Error Handling

- [ ] Custom error handlers registered for all relevant HTTP codes
- [ ] API errors return JSON, not HTML
- [ ] Error response format is consistent (e.g., `{"error": "...", "message": "...", "status_code": N}`)
- [ ] 500 errors are logged with full traceback
- [ ] 500 errors do not expose internal details in production
- [ ] `abort()` used with descriptive messages
- [ ] Handlers registered in order: specific -> generic

## Context Usage

- [ ] `current_app` used (not imported `app`) in blueprints and services
- [ ] `g` used correctly for per-request caching
- [ ] `request` used only in view functions
- [ ] `session` used correctly (cleared on login, `permanent` flag set appropriately)
- [ ] No app/request context usage at module import time

## Templates (if applicable)

- [ ] Jinja autoescape is on (Flask default -- verify not disabled)
- [ ] HTML attributes are quoted: `<input value="{{ value }}">`
- [ ] `|safe` not used with user-supplied data
- [ ] Templates in subdirectories named after blueprint
- [ ] Base template with blocks for inheritance

## Testing

- [ ] `tests/conftest.py` exists with `app`, `client`, `runner` fixtures
- [ ] `app` fixture uses factory with `TestingConfig`
- [ ] Tests exist for:
  - [ ] Factory function (app creation, config loading)
  - [ ] Each blueprint endpoint (happy path + error cases)
  - [ ] Error handlers (404, 400, 500, etc.)
  - [ ] Custom CLI commands (if any)
- [ ] Tests can run with `python -m pytest` without manual setup
- [ ] Test files are named `test_*.py`
- [ ] Test functions are named `test_*`
- [ ] Session tests use `with client:` or `session_transaction()`

## Deployment Readiness

- [ ] `wsgi.py` entry point exists
- [ ] Production WSGI server configured (Gunicorn/Waitress)
- [ ] `gunicorn.conf.py` or equivalent present
- [ ] `.env.example` documents all required env vars
- [ ] Health check endpoint exists
- [ ] Static files served by reverse proxy (not Flask)
- [ ] Logging configured for production
- [ ] Error monitoring configured (Sentry or similar)

## General Code Quality

- [ ] Python 3.10+ syntax used (if project targets 3.10+)
- [ ] No commented-out code left in
- [ ] No `print()` statements (use `app.logger` or `logging`)
- [ ] No `import *` statements
- [ ] Docstrings on public functions and classes
- [ ] `requirements.txt` or `pyproject.toml` lists all dependencies
- [ ] No unused imports
