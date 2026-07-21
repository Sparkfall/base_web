# Flask Project Structure Reference

## Decision Flowchart

```
How many routes will your app have?
│
├── < 3 routes, demo/prototype
│   → Level 1: Single File
│   → hello.py with create_app() and a few routes
│   → OK to use global app for demos, but factory is still recommended
│
├── 3–20 routes, small/medium project
│   → Level 2: Package (Flaskr Tutorial Style)
│   → flaskr/ package with per-module blueprints
│   → tests/ with conftest.py
│   → instance/ folder
│
└── 20+ routes, production, multiple business domains
    → Level 3: Factory + Blueprint + Services
    → app/ package with blueprints/, services/
    → Full config, error handling, security, logging
    → WSGI server config included
```

---

## Level 1: Single File (Demo/Prototype)

### Structure
```
project/
├── hello.py          # Application factory and all routes
├── pyproject.toml
└── .venv/
```

### hello.py (Complete Example)
```python
"""Minimal Flask demo application."""
import os
from flask import Flask, jsonify

def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY', 'dev'),
    )
    if test_config:
        app.config.from_mapping(test_config)

    @app.route('/')
    def index():
        return jsonify(message='Hello, World!')

    @app.route('/health')
    def health():
        return jsonify(status='ok')

    return app
```

### When to Use
- Quick demos or prototypes shared with other developers
- Single-purpose microservice with ≤3 endpoints
- Learning exercises

### Limitations
- No separation of concerns (all code in one file)
- Difficult to test individual components
- No blueprint isolation
- Will need restructuring as the project grows
- Not suitable for team development

---

## Level 2: Package (Flaskr Tutorial Style)

### Structure
```
project/
├── pyproject.toml
├── flaskr/
│   ├── __init__.py      # create_app() factory
│   ├── db.py            # Database helpers
│   ├── auth.py          # Authentication blueprint
│   ├── blog.py          # Blog blueprint
│   ├── schema.sql       # DB schema
│   ├── templates/
│   │   ├── base.html
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   └── blog/
│   │       ├── index.html
│   │       ├── create.html
│   │       └── update.html
│   └── static/
│       └── style.css
├── tests/
│   ├── conftest.py      # pytest fixtures
│   ├── data.sql         # Test data
│   ├── test_factory.py
│   ├── test_db.py
│   ├── test_auth.py
│   └── test_blog.py
└── instance/            # git-ignored
    └── config.py
```

### flaskr/__init__.py (Key Pattern)
```python
import os
from flask import Flask

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, 'flaskr.sqlite'),
    )
    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    # Import and register blueprints INSIDE the factory
    from . import db
    db.init_app(app)

    from . import auth
    app.register_blueprint(auth.bp)

    from . import blog
    app.register_blueprint(blog.bp)
    app.add_url_rule('/', endpoint='index')

    return app
```

### When to Use
- Small to medium projects (3–20 routes)
- Single developer or very small team
- Projects that may grow but aren't large yet
- Following the official Flask tutorial pattern

### Key Characteristics
- Blueprints are per-module files (auth.py, blog.py) within the package
- Database helpers in db.py (not a full ORM layer)
- Templates organized by blueprint
- Tests mirror the package structure
- instance/ folder for deployment config (git-ignored)

---

## Level 3: Factory + Blueprint + Services (Production)

### Structure
```
project/
├── pyproject.toml
├── wsgi.py                        # WSGI entry point
├── gunicorn.conf.py               # Production server config
├── .env.example                   # Environment variable template
├── app/
│   ├── __init__.py                # create_app() ONLY
│   ├── config.py                  # Configuration classes
│   ├── extensions.py              # Extension instances (NO app binding)
│   ├── errors.py                  # Error handler registration
│   ├── security.py                # Security headers & middleware
│   ├── logging_config.py          # Logging setup
│   ├── responses.py               # Unified API response helpers
│   ├── cli.py                     # Custom CLI commands
│   ├── blueprints/
│   │   ├── __init__.py
│   │   ├── health.py              # Health check endpoints
│   │   └── api_v1.py              # API v1 endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   └── example_service.py     # Business logic layer
│   ├── templates/                 # (if rendering HTML)
│   └── static/                    # (if serving static files)
├── tests/
│   ├── conftest.py                # Shared pytest fixtures
│   ├── test_factory.py
│   ├── test_health.py
│   ├── test_errors.py
│   └── test_api_v1.py
└── instance/                      # git-ignored deployment config
    └── config.py
```

### When to Use
- Production applications (20+ routes)
- Multi-domain applications (users, orders, products, admin)
- Team development (separation of concerns)
- JSON APIs with versioning
- Apps requiring comprehensive error handling, security, and logging

---

## Directory Responsibilities

### app/__init__.py
**Purpose:** The application factory ONLY. Creates and configures the Flask app instance.

**Contains:** `create_app()` function. Nothing else.

**Does NOT contain:** Route definitions, error handlers, extension initialization logic, business logic.

### app/config.py
**Purpose:** Configuration class hierarchy.

**Contains:** `Config` (base), `DevelopmentConfig`, `TestingConfig`, `ProductionConfig`. A `config_by_name` dictionary for environment selection.

**Does NOT contain:** Secrets (these come from environment variables), app creation logic, routes.

### app/extensions.py
**Purpose:** Extension objects at module level, NOT bound to any app.

**Contains:** `db = SQLAlchemy()`, `migrate = Migrate()`, `cache = Cache()`, etc. Each is an uninitialized extension instance.

**Does NOT contain:** `app = Flask(__name__)`, any call to `extension.init_app(app)`, any import of the Flask app.

**Pattern (Fat Model):**
```python
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()
```

**Pattern (Lazy Init in Factory):**
```python
# In app/__init__.py create_app():
from app.extensions import db, migrate
db.init_app(app)
migrate.init_app(app, db)
```

### app/errors.py
**Purpose:** Centralized error handler registration.

**Contains:** `register_error_handlers(app)` function, custom exception classes (e.g., `APIException`), handler functions for each HTTP status code.

### app/security.py
**Purpose:** Security configuration applied to every response.

**Contains:** `register_security(app)` function, after_request handler setting security headers (HSTS, CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy).

### app/logging_config.py
**Purpose:** Consistent logging setup.

**Contains:** `configure_logging(app)` function, dictConfig configuration, optional SMTP handler, request context formatter.

### app/responses.py
**Purpose:** Unified API response formatting.

**Contains:** `success_response()`, `error_response()`, `paginated_response()` helper functions.

### app/cli.py
**Purpose:** Custom Flask CLI commands.

**Contains:** `register_commands(app)` function, Click-decorated command functions.

### app/blueprints/
**Purpose:** Route definitions organized by business domain.

**Contains:** One module per business domain (e.g., `health.py`, `users.py`, `products.py`). Each module defines a `Blueprint` object and view functions.

**Each blueprint file contains:**
- Blueprint definition with `url_prefix`
- View functions (route handlers)
- Request validation (what comes from the request)
- Calls to service layer for business logic
- Response formatting

**Does NOT contain:** Business logic (delegate to services), direct database queries (delegate to services or models), configuration.

### app/services/
**Purpose:** Business logic layer, separated from HTTP concerns.

**Contains:** Classes or functions implementing business rules. Receives and returns plain Python data (not Flask request/response objects).

**Does NOT contain:** Any import of `flask.request`, `flask.session`, or route decorators. Services should be testable without an HTTP request.

### app/templates/
**Purpose:** Jinja2 HTML templates.

**Convention:** Blueprint-specific templates go in a subdirectory named after the blueprint: `templates/admin/index.html`, `templates/blog/post.html`.

### app/static/
**Purpose:** Static files (CSS, JS, images).

**Note:** In production, static files should be served by the reverse proxy (Nginx), not Flask.

### tests/
**Purpose:** All test modules.

**conftest.py contains:** `app`, `client`, `runner` fixtures shared across test modules.

**Test files:** `test_<module>.py` naming convention. Functions start with `test_`.

### instance/
**Purpose:** Deployment-specific configuration NOT in version control.

**Contains:** `config.py` overriding default config values with production secrets.

**gitignore:** `instance/` must be in .gitignore.

---

## Anti-Patterns to Avoid

| Anti-Pattern | Why It's Wrong | Correct Approach |
|-------------|---------------|-----------------|
| `app = Flask(__name__)` at module top (in non-demo projects) | Prevents testing isolation, causes circular imports | Use `create_app()` factory |
| Business logic in view functions | Hard to test, hard to reuse, violates separation of concerns | Extract business logic into services/ |
| `from app import app` in blueprints | Circular import, app not available in factory pattern | Use `current_app` proxy |
| `import *` in `__init__.py` | Pollutes namespace, hides dependencies | Explicit imports |
| `SECRET_KEY = 'hardcoded-string'` | Security vulnerability, key in version control | Use `os.environ.get('SECRET_KEY')` |
| `app.run()` or `app.run(debug=True)` in production code | Development server not for production | Use Gunicorn/Waitress WSGI server |
| Hardcoding paths (e.g., `/home/user/app/`) | Not portable across environments | Use `app.instance_path`, `os.path.join` |
| Extension init with app at module level | Locks extension to one app instance | Module-level create, factory `init_app()` |
| No tests | Regression risk, no documentation of expected behavior | Always include tests/ with conftest.py |
