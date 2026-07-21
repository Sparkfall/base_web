---
name: flask-development-paradigm
description: Use this skill when creating, refactoring, reviewing, testing, or deploying Flask applications, especially when applying official Flask patterns such as application factories, blueprints, configuration, testing, security, and production deployment.
---

# Flask Development Paradigm

> **Version:** 1.0 | **Flask Target:** 3.1.x | **Python:** 3.10+

This skill codifies the official Flask development patterns from the [Flask Documentation](https://flask.palletsprojects.com/en/stable/) into executable rules for Claude. All mandatory rules are traceable to Flask/Pallets official documentation.

---

## 1. When to Use This Skill

This skill triggers automatically when the user's request involves Flask application development. Trigger phrases include:

- "Create a Flask app / API / project"
- "Refactor this Flask code / project"
- "Review this Flask application"
- "Deploy this Flask app to production"
- "Add a blueprint / endpoint / route to this Flask project"
- "Add tests to this Flask application"
- "Configure Flask for production / security"
- "Set up project structure for Flask"
- "Convert single-file Flask to package"
- "How should I organize this Flask project?"
- "Apply Flask best practices"
- "Flask application factory / blueprint / config"
- "Flask error handling / security headers / logging"
- "Set up pytest for Flask"

---

## 2. Core Principles

### 2.1 Application Factory is the Default
Always use the `create_app()` factory function. Global `app = Flask(__name__)` at module level is only acceptable for single-file demos under 3 routes. The factory pattern enables testing isolation, multiple instances, and avoids circular imports. **Source:** [Application Factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/), [Tutorial: Application Setup](https://flask.palletsprojects.com/en/stable/tutorial/factory/).

### 2.2 Extensions at Module Level, `init_app()` in Factory
Create extension objects (`db = SQLAlchemy()`) at module level in `extensions.py`. Call `extension.init_app(app)` inside the factory. Never bind an extension to a specific app at import time. **Source:** [Factories & Extensions](https://flask.palletsprojects.com/en/stable/patterns/appfactories/#factories-extensions).

### 2.3 Blueprints for Business Modules
Split the application by business domain (users, products, admin), not by technical layer (views, models, controllers). Each blueprint is a self-contained module with its own routes, templates, and static files. **Source:** [Modular Applications with Blueprints](https://flask.palletsprojects.com/en/stable/blueprints/).

### 2.4 Config via Classes with Inheritance
Use a base `Config` class with secure defaults. Create `DevelopmentConfig`, `TestingConfig`, `ProductionConfig` subclasses that override only what differs. Select via `FLASK_ENV` environment variable. **Source:** [Configuration Handling: Development / Production](https://flask.palletsprojects.com/en/stable/config/#development-production).

### 2.5 Never Depend on `app` at Import Time
Use `current_app`, `g`, `request`, `session` proxies inside view functions. Never do `from app import app` in blueprint or service modules. This prevents circular imports and enables the factory pattern. **Source:** [The Application Context](https://flask.palletsprojects.com/en/stable/appcontext/).

### 2.6 Debug Mode OFF in Production
`DEBUG = False` in production config class. Use the `--debug` CLI flag for development, never hardcode it. The interactive debugger can execute arbitrary code. **Source:** [DEBUG config](https://flask.palletsprojects.com/en/stable/config/#DEBUG), [Security Considerations](https://flask.palletsprojects.com/en/stable/web-security/).

### 2.7 Thin View Functions
View functions parse requests, call services, and format responses. They do NOT contain business logic, direct database queries, or complex validation. Move that logic to `services/`. **Source:** This follows from the separation of concerns demonstrated in the [Tutorial](https://flask.palletsprojects.com/en/stable/tutorial/) where blueprints delegate to db helpers.

### 2.8 Security Headers on Every Response
Every response must set: `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Content-Security-Policy`. In production, add `Strict-Transport-Security`. Use `@app.after_request` to set them. **Source:** [Security Headers](https://flask.palletsprojects.com/en/stable/web-security/#security-headers).

### 2.9 Tests with pytest + Fixtures
All tests use pytest. `tests/conftest.py` provides `app`, `client`, `runner` fixtures. The `app` fixture uses the factory with `TestingConfig`. **Source:** [Testing Flask Applications](https://flask.palletsprojects.com/en/stable/testing/).

### 2.10 Never the Development Server for Production
Always use a WSGI server (Gunicorn on Linux, Waitress on Windows) behind a reverse proxy (Nginx). The Flask development server is not secure, stable, or efficient. **Source:** [Deploying to Production](https://flask.palletsprojects.com/en/stable/deploying/).

---

## 3. Default Decision Policy

### 3.1 Minimal Demo / Prototype (< 3 Routes)
**Decision:** Single file with factory. Global `app` is acceptable but factory is still preferred.
**Deliverables:**
- `app.py` with `create_app()` and all routes
- `pyproject.toml` (or `requirements.txt`) with `flask`
- `README.md` noting this is not production-ready

### 3.2 Medium Project (3–20 Routes)
**Decision:** Package with factory and per-module blueprints (Flaskr tutorial style).
**Required files:**
- `pyproject.toml`
- `<package>/__init__.py` (factory)
- `<package>/config.py` (config classes)
- `<package>/extensions.py` (extension instances)
- `<package>/<blueprint>.py` (one file per business domain)
- `tests/conftest.py` (fixtures)
- `tests/test_*.py` (test modules)

### 3.3 Production API (20+ Routes, Team Development)
**Decision:** Full factory + blueprint + services structure with all security, logging, and deployment configuration.
**Required files:**
- Everything from Medium Project, PLUS:
- `wsgi.py` (WSGI entry point)
- `gunicorn.conf.py` or Waitress config
- `.env.example`
- `app/errors.py` (error handlers)
- `app/security.py` (security headers)
- `app/logging_config.py` (logging setup)
- `app/responses.py` (unified API responses)
- `app/cli.py` (custom commands)
- `app/blueprints/` (one per domain)
- `app/services/` (business logic layer)
- Comprehensive test suite

### 3.4 Existing Repo Refactor
**Decision:** Read first, propose incrementally, never rewrite blindly.
**Approach:**
1. Read the existing project structure
2. Identify anti-patterns (global app, no factory, business logic in views, no tests, no security headers)
3. Propose incremental changes, prioritizing:
   a. Extract `create_app()` factory (keeps existing routes working)
   b. Add configuration classes
   c. Split into blueprints
   d. Add error handlers
   e. Add security headers
   f. Add tests
4. Ask for confirmation before each major refactoring step

---

## 4. Flask Architecture Rules

### 4.1 Project Structure Decision Tree
```
Routes < 3, demo only?
├── Yes → single app.py with create_app()
└── No → Routes 3-20?
    ├── Yes → package with per-module blueprints
    └── No → factory + blueprint + services (production structure)
```

### 4.2 Directory Responsibilities
| Directory/File | Purpose |
|---------------|---------|
| `app/__init__.py` | `create_app()` factory ONLY |
| `app/config.py` | Class-based configuration hierarchy |
| `app/extensions.py` | Module-level extension instances (no app bound) |
| `app/errors.py` | `register_error_handlers(app)` and custom exceptions |
| `app/security.py` | `register_security(app)` and after_request handlers |
| `app/logging_config.py` | `configure_logging(app)` with dictConfig |
| `app/responses.py` | `success_response()`, `error_response()`, `paginated_response()` |
| `app/cli.py` | `register_commands(app)` with Click-decorated functions |
| `app/blueprints/` | One module per business domain, each defines a `Blueprint` |
| `app/services/` | Business logic classes/functions, no Flask imports |
| `app/templates/` | Jinja templates, subdirectory per blueprint |
| `app/static/` | Static files (CSS, JS, images) |
| `tests/` | pytest modules, `conftest.py` with fixtures |
| `instance/` | Deployment config, git-ignored |

### 4.3 Anti-Patterns (NEVER do these)
- `app = Flask(__name__)` at module top in non-demo code
- Business logic inside route functions
- `from app import app` in any module (use `current_app`)
- `SECRET_KEY = 'hardcoded-string'` (use environment variable)
- `app.run()` or `app.run(debug=True)` (use CLI or WSGI server)
- Hardcoded file paths (use `app.instance_path`, `os.path.join`)
- Extension init with app at module level (`db = SQLAlchemy(app)`)
- No tests
- `import *` in `__init__.py`

---

## 5. Application Factory Rules

### 5.1 Required Signature
```python
def create_app(test_config=None):
    """Create and configure the Flask application."""
```

### 5.2 Required Steps (in order)
1. `app = Flask(__name__, instance_relative_config=True)`
2. `app.config.from_object(config_by_name[env])` — load default config
3. `app.config.from_pyfile('config.py', silent=True)` — instance overrides
4. If `test_config`: `app.config.from_mapping(test_config)` — test overrides
5. `app.config.from_prefixed_env()` — environment variable overrides
6. `os.makedirs(app.instance_path, exist_ok=True)`
7. Import and init extensions: `from app.extensions import db; db.init_app(app)`
8. Import and register blueprints: `app.register_blueprint(health_bp)`
9. Call `register_error_handlers(app)`
10. Call `register_security(app)`
11. Call `register_commands(app)` (if CLI commands exist)
12. `return app`

### 5.3 All imports that depend on app configuration must go INSIDE the factory function
```python
# ✅ CORRECT
def create_app():
    app = Flask(__name__)
    from app.blueprints.users import users_bp  # inside, not at top
    app.register_blueprint(users_bp)
    return app

# ❌ WRONG: import at module level causes circular import
from app.blueprints.users import users_bp  # needs app, but app doesn't exist yet!
```

---

## 6. Blueprint Rules

### 6.1 Organization
- One blueprint per business domain: `users`, `products`, `orders`, `admin`, `health`
- Blueprint name = domain name (lowercase, underscore_separated)
- URL prefix = `/<domain>` (e.g., `/users`, `/products`)
- File: `app/blueprints/<domain>.py`
- Blueprint variable: `<domain>_bp = Blueprint(...)`

### 6.2 Blueprint Creation Template
```python
# app/blueprints/users.py
from flask import Blueprint

users_bp = Blueprint(
    'users',                    # Blueprint name (used in url_for)
    __name__,                   # For resource folder location
    url_prefix='/users',        # All routes prefixed
    template_folder='templates', # Optional
    static_folder='static',     # Optional
)
```

### 6.3 What Goes in View Functions
- Parse request data (`request.args`, `request.json`, `request.form`)
- Call service layer
- Return response with appropriate status code
- Handle HTTP-specific concerns (redirects, cookies)

### 6.4 What Does NOT Go in View Functions
- Business logic (→ `services/`)
- Database queries (→ `services/` or repository layer)
- Complex data validation (→ `services/` or validators)
- External API calls (→ `services/`)

### 6.5 Template Convention
Blueprint templates go in a subdirectory named after the blueprint:
```
app/blueprints/admin/templates/admin/index.html
```
Render with: `render_template('admin/index.html')`

### 6.6 Blueprint Error Handlers
404/405 handlers in blueprints only fire for `abort()` within view functions, NOT for routing errors. For routing-level 404 by path prefix, use app-level handlers checking `request.path`.

---

## 7. Configuration Rules

### 7.1 Class Hierarchy (Required)
```python
class Config:
    """Base: secure defaults for all environments."""
    SECRET_KEY = os.environ.get('SECRET_KEY')
    DEBUG = False
    TESTING = False
    # ... all secure defaults

class DevelopmentConfig(Config):
    DEBUG = True
    SESSION_COOKIE_SECURE = False

class TestingConfig(Config):
    TESTING = True
    SESSION_COOKIE_SECURE = False

class ProductionConfig(Config):
    pass  # inherits all secure defaults
```

### 7.2 Never Hardcode
`SECRET_KEY`, database URLs, API keys, email credentials, any password or token.

### 7.3 Instance Folder
- Located outside the app package
- Git-ignored
- Contains `config.py` with deployment-specific overrides
- Accessed via `app.instance_path`

### 7.4 Environment Selection
```python
import os
env = os.environ.get('FLASK_ENV', 'production')
app.config.from_object(config_by_name[env])
```

---

## 8. Request / Application Context Rules

### 8.1 Proxies (use these, never the app object)
| Proxy | Purpose | Available During |
|-------|---------|-----------------|
| `current_app` | Access app config, logger | App context |
| `g` | Per-request temporary storage | App context |
| `request` | Incoming request data | Request context |
| `session` | User session data | Request context |

### 8.2 Context Availability
- View functions: both app and request context available
- `create_app()` function: app object directly available (not in context yet)
- `app.app_context()`: manually push for CLI, tests, scripts
- `app.test_request_context()`: manually push for testing

### 8.3 Circular Import Prevention
- Blueprints: never import `app`, use `current_app`
- Services: never import `request` or `session`, take parameters
- Extensions: never import `app` at module level

---

## 9. Testing Rules

### 9.1 Required Fixtures (in `conftest.py`)
```python
@pytest.fixture
def app():
    app = create_app(test_config={'TESTING': True, 'SECRET_KEY': 'test-key'})
    yield app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()
```

### 9.2 Test Types
- **GET:** `client.get('/path', query_string={})`
- **POST JSON:** `client.post('/path', json={})`
- **POST Form:** `client.post('/path', data={})`
- **Session:** `with client:` or `with client.session_transaction() as s:`
- **CLI:** `runner.invoke(args='command')`
- **Context:** `with app.app_context():` or `with app.test_request_context():`

### 9.3 Assertions
Always assert: `status_code`, response body (`.json` or `.data`), and headers when relevant.

---

## 10. Error Handling Rules

### 10.1 Custom Exception
```python
class APIException(Exception):
    def __init__(self, message, status_code=400, error_code=None, details=None):
        ...
    def to_dict(self):
        return {'error': ..., 'message': ..., 'status_code': ..., 'details': ...}
```

### 10.2 Handler Registration Order
1. Custom business exceptions (`APIException`)
2. Specific HTTP codes (400, 401, 403, 404, 405, 500)
3. `werkzeug.exceptions.HTTPException` (generic JSON converter)
4. `Exception` (last-resort 500)

### 10.3 JSON Error Format
```json
{
  "error": "machine_readable_code",
  "message": "Human readable description",
  "status_code": 400,
  "details": {"field": "email", "reason": "invalid format"}
}
```

---

## 11. Security Rules

### 11.1 Must-Set Headers
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: SAMEORIGIN`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Content-Security-Policy: default-src 'self'`
- `Strict-Transport-Security: max-age=31536000; includeSubDomains` (production only)

### 11.2 Session Cookie
- `SESSION_COOKIE_SECURE = True` (False in dev)
- `SESSION_COOKIE_HTTPONLY = True`
- `SESSION_COOKIE_SAMESITE = 'Lax'`

### 11.3 Other Security
- `TRUSTED_HOSTS = ['example.com', '.example.com']` in production
- `MAX_CONTENT_LENGTH` set (default is None — set it explicitly)
- `DEBUG = False` in production
- `SECRET_KEY` from environment, never in code
- CSRF: Flask doesn't include it. Use Flask-WTF or manual token pattern.
- XSS: Jinja autoescape is ON. Always quote HTML attributes. Avoid `|safe` with user data.
- File uploads: validate types, use `secure_filename()`, set `Content-Disposition: attachment`.

### 11.4 ProxyFix (when behind reverse proxy)
```python
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
```

---

## 12. Deployment Rules

### 12.1 Never Use Development Server
The built-in `flask run` is for development only. It is not secure, stable, or efficient.

### 12.2 WSGI Server
- **Linux/macOS:** Gunicorn (`gunicorn 'app:create_app()'`)
- **Windows:** Waitress (`waitress-serve 'app:create_app()'`)

### 12.3 Reverse Proxy
Nginx (or Apache) in front of WSGI server for: TLS termination, static files, rate limiting, request buffering.

### 12.4 Production Checklist (Quick Reference)
DEBUG=False | SECRET_KEY from env | SESSION_COOKIE_SECURE=True | TRUSTED_HOSTS set | MAX_CONTENT_LENGTH set | Security headers configured | ProxyFix configured | WSGI server used | HTTPS enforced | Health check endpoint | Error monitoring (Sentry) | Process manager (systemd/supervisor)

---

## 13. Code Generation Rules

### 13.1 When Generating New Flask Code
- Default to factory + blueprint + services structure
- Always include config classes
- Always include error handlers
- Always include security headers
- Always include tests (at minimum a conftest.py and test_factory.py)
- Use Python 3.10+ syntax (type hints encouraged but not required for Flask decorators)

### 13.2 Minimal Demo Exception
If the user explicitly asks for the minimum possible code, a single file with factory is acceptable. Include a comment noting it's not production-ready.

### 13.3 Must-Generate Files for Production Projects
config.py, extensions.py, errors.py, security.py, conftest.py, wsgi.py, gunicorn.conf.py

### 13.4 Review Before Modifying Existing Code
Read the project structure first. Identify anti-patterns. Propose specific changes. Don't rewrite everything at once.

### 13.5 When NOT to Add Extensions
- Don't add SQLAlchemy if the user hasn't asked for a database
- Don't add Flask-Login if there's no authentication requirement
- Don't add Celery if there's no async task requirement
- Don't add Flask-Admin unless admin interface is specifically requested
- A simple flask project should stay simple

---

## 14. Review Checklist (Summary)

When reviewing a Flask project, check:
- [ ] Uses application factory (`create_app()`)
- [ ] Extensions are module-level, `init_app()` in factory
- [ ] Blueprints organized by business domain
- [ ] Config uses class hierarchy with environment selection
- [ ] No hardcoded secrets
- [ ] Debug mode off for production
- [ ] Security headers on every response
- [ ] Session cookies properly configured
- [ ] Error handlers registered (including JSON converters)
- [ ] Unified API error response format
- [ ] `ProxyFix` configured if behind reverse proxy
- [ ] Tests with pytest fixtures
- [ ] WSGI server configured (not dev server)
- [ ] No business logic in view functions
- [ ] No circular imports (no `from app import app`)

---

## 15. Examples of Trigger Requests

The following user messages should trigger this skill:

1. "Create a Flask API for managing products"
2. "How do I structure a Flask project?"
3. "Refactor this Flask app to use blueprints"
4. "Add tests to my Flask application"
5. "Configure Flask for production deployment"
6. "Review my Flask code for security issues"
7. "Set up Flask with application factory"
8. "How do I handle errors in Flask properly?"
9. "Deploy my Flask app with Gunicorn and Nginx"
10. "Add proper logging to my Flask application"
11. "Convert my single-file Flask app to a proper package"
12. "Set up Flask configuration for dev/test/prod"
13. "Add health check endpoints to my Flask API"
14. "What security headers should I add to Flask?"
15. "How do I avoid circular imports in Flask?"
16. "Create a Flask blueprint for the admin panel"
17. "Set up pytest for my Flask application"
18. "Write a Flask API with proper error handling"
19. "How should I organize templates in Flask blueprints?"
20. "Set up CORS and security for my Flask API"

---

## 16. Supplemental Reference Files

This SKILL.md contains the essential rules. For deeper detail, read these files only when needed:

| Reference File | When to Read |
|---------------|-------------|
| `references/official-docs-map.md` | When you need to cite or verify the official source for a rule |
| `references/project-structure.md` | When deciding directory layout for a new or growing project |
| `references/app-factory-blueprint-patterns.md` | When implementing factories, blueprints, or fixing circular imports |
| `references/configuration-security.md` | When setting up configuration or hardening security |
| `references/testing-error-handling.md` | When writing tests or configuring error handlers |
| `references/deployment.md` | When preparing for production deployment |

The `examples/` directory contains standalone, runnable Python files demonstrating each pattern.
The `templates/` directory contains complete starter projects you can copy and modify.
The `checklists/` directory contains detailed checklists for new projects, code review, security, and deployment.
