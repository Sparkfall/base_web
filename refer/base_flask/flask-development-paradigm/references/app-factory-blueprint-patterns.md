# Application Factory & Blueprint Patterns

> **Sources:** [Application Factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/), [Blueprints](https://flask.palletsprojects.com/en/stable/blueprints/), [Tutorial: Application Setup](https://flask.palletsprojects.com/en/stable/tutorial/factory/)

## The Application Factory

### Why Factory?

1. **Testing isolation.** Each test creates a fresh app instance with `test_config`, so tests don't interfere with each other. You can test different configurations (e.g., different database URLs) without filesystem-level config files.

2. **Multiple instances.** Run the same application code with different configurations in the same process — useful for staging vs. production comparisons or multi-tenant scenarios.

3. **No import-time side effects.** Because the app is created inside a function, no code runs at import time that depends on the app being configured. This eliminates circular imports entirely.

4. **Flask CLI auto-detection.** Flask automatically detects `create_app` or `make_app` functions. Run with `flask --app myapp run` and Flask finds the factory.

### The Canonical `create_app()` Function

Here is the complete, step-by-step factory function following official Flask patterns:

```python
# app/__init__.py
"""Application factory for Flask application."""
import os
from flask import Flask


def create_app(test_config=None):
    """Create and configure the Flask application.

    Args:
        test_config: Optional dict of config overrides for testing.

    Returns:
        Configured Flask application instance.
    """
    # ── Step 1: Create the Flask instance ──────────────────────
    # instance_relative_config=True means config file paths
    # are relative to the instance/ folder, not the app package.
    app = Flask(__name__, instance_relative_config=True)

    # ── Step 2: Load default configuration from class ──────────
    from app.config import config_by_name
    env = os.environ.get('FLASK_ENV', 'production')
    app.config.from_object(config_by_name[env])

    # ── Step 3: Override with instance config (deployment secrets) ──
    # silent=True means no error if config.py doesn't exist (e.g., in CI).
    app.config.from_pyfile('config.py', silent=True)

    # ── Step 4: Override with test config (if provided) ────────
    if test_config is not None:
        app.config.from_mapping(test_config)

    # ── Step 5: Load environment variables ─────────────────────
    # Loads all FLASK_* env vars into app.config, minus the prefix.
    app.config.from_prefixed_env()

    # ── Step 6: Ensure instance folder exists ──────────────────
    os.makedirs(app.instance_path, exist_ok=True)

    # ── Step 7: Initialize extensions ──────────────────────────
    # IMPORTANT: Imports are INSIDE the function to avoid circular imports.
    # Extensions are module-level objects; init_app binds them to this app.
    from app.extensions import db, migrate
    db.init_app(app)
    migrate.init_app(app, db)

    # ── Step 8: Register blueprints ────────────────────────────
    from app.blueprints.health import health_bp
    from app.blueprints.api_v1 import api_v1_bp
    app.register_blueprint(health_bp)
    app.register_blueprint(api_v1_bp, url_prefix='/api/v1')

    # ── Step 9: Register error handlers ────────────────────────
    from app.errors import register_error_handlers
    register_error_handlers(app)

    # ── Step 10: Register security headers ─────────────────────
    from app.security import register_security
    register_security(app)

    # ── Step 11: Register CLI commands ─────────────────────────
    from app.cli import register_commands
    register_commands(app)

    # ── Step 12: Return the configured application ─────────────
    return app
```

### Flask CLI Auto-Detection

Flask's CLI (Click) automatically detects factories:

```bash
# Basic usage — Flask finds create_app() in the package
flask --app app run

# Passing arguments to the factory
flask --app "app:create_app(debug=True)" run

# Specifying a different factory name
flask --app "app:create_app" run
```

The factory must be named `create_app` or `make_app` and be importable from the package.

### Factory Improvements (from Official Docs)

The official [Application Factories](https://flask.palletsprojects.com/en/stable/patterns/appfactories/#factory-improvements) page recommends:

1. Pass config values directly (not just a filename) for testing — done via `test_config` parameter.
2. Call blueprint setup functions in the factory — blueprints can expose a `register()` function that the factory calls.
3. Add WSGI middleware in the factory — e.g., `ProxyFix`:

```python
from werkzeug.middleware.proxy_fix import ProxyFix

def create_app():
    app = Flask(__name__)
    # ... other setup ...

    # Apply WSGI middleware
    app.wsgi_app = ProxyFix(
        app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1
    )
    return app
```

---

## Blueprint Patterns

### Why Blueprints?

From the [official docs](https://flask.palletsprojects.com/en/stable/blueprints/#why-blueprints):

- Factor an application into a set of reusable components
- Register at a URL prefix and/or subdomain
- Register multiple times with different URL rules
- Provide template filters, static files, and templates
- Central means for Flask extensions to register operations

**Key insight:** A blueprint is NOT a pluggable app — it's a set of operations recorded for later registration on an application. Multiple applications can use the same blueprint.

### Creating Blueprints

```python
# app/blueprints/users.py
from flask import Blueprint, jsonify, request
from app.services.user_service import UserService

# Name = 'users' — used in url_for('users.get_user')
# __name__ — used to locate the blueprint's resource folder
# url_prefix — all routes in this blueprint are under /users
users_bp = Blueprint('users', __name__, url_prefix='/users')

@users_bp.route('/')
def list_users():
    """GET /users — List all users."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    users = UserService.get_users(page=page, per_page=per_page)
    return jsonify(users)

@users_bp.route('/<int:user_id>')
def get_user(user_id):
    """GET /users/<id> — Get a single user."""
    user = UserService.get_user(user_id)
    if user is None:
        from flask import abort
        abort(404, description=f'User {user_id} not found')
    return jsonify(user)
```

### What Goes IN Views vs. What Stays OUT

**IN view functions (blueprint routes):**
- Parsing request data (`request.args`, `request.json`, `request.form`)
- Calling service-layer functions with parsed data
- Formatting the HTTP response (status codes, headers)
- Handling HTTP-specific concerns (redirects, cookies, sessions)

**OUT of view functions (in services):**
- Business logic and rules
- Database queries and ORM operations
- Complex data validation (use services or dedicated validators)
- Data transformation that isn't response formatting
- External API calls (use services as adapters)

```python
# ❌ BAD: Business logic in view
@users_bp.route('/<int:user_id>')
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        abort(404)
    if user.deleted_at:
        abort(410)
    if not user.is_active:
        abort(403)
    return jsonify(user.to_dict())

# ✅ GOOD: Business logic in service, view is thin
@users_bp.route('/<int:user_id>')
def get_user(user_id):
    try:
        user_data = UserService.get_user(user_id)
        return jsonify(user_data)
    except UserService.NotFound:
        abort(404, description=f'User {user_id} not found')
    except UserService.UserDeleted:
        abort(410)
    except UserService.UserInactive:
        abort(403)
```

### Blueprint Registration Patterns

```python
# Basic registration
app.register_blueprint(health_bp)

# With URL prefix
app.register_blueprint(api_bp, url_prefix='/api/v1')

# Nesting blueprints
parent = Blueprint('parent', __name__, url_prefix='/parent')
child = Blueprint('child', __name__, url_prefix='/child')
parent.register_blueprint(child)
app.register_blueprint(parent)
# Child URL: /parent/child/...
# Endpoint: parent.child.view_name

# Blueprint with subdomain
admin_bp = Blueprint('admin', __name__, subdomain='admin')
app.register_blueprint(admin_bp)
```

### Blueprint Resources

**Static Files:**
```python
admin = Blueprint('admin', __name__, static_folder='static', static_url_path='/admin/static')
# Accessed at: /admin/static/style.css
# url_for('admin.static', filename='style.css')
```

**Templates:**
```python
admin = Blueprint('admin', __name__, template_folder='templates')
# Templates located at: app/blueprints/admin/templates/admin/index.html
# Render with: render_template('admin/index.html')
# The subdirectory prevents accidental override by app-level templates
```

### URL Generation with Blueprints

```python
# Full endpoint path
url_for('users.get_user', user_id=5)  # → /users/5

# Relative (within same blueprint)
url_for('.get_user', user_id=5)       # → /users/5
url_for('.list_users')                 # → /users/
```

### Blueprint Error Handlers

```python
@users_bp.errorhandler(404)
def user_not_found(e):
    return jsonify(error='User not found'), 404

@users_bp.errorhandler(400)
def bad_user_request(e):
    return jsonify(error=str(e)), 400
```

**Critical caveat for 404/405:** Blueprint error handlers for 404 and 405 are ONLY triggered by `abort()` or `raise` within that blueprint's view functions. They are NOT triggered by routing errors (e.g., accessing `/nonexistent`). The application cannot know which blueprint "owns" a URL that wasn't matched.

**Solution for routing-level 404/405:** Register at the app level and inspect `request.path`:

```python
@app.errorhandler(404)
def handle_404(e):
    if request.path.startswith('/api/'):
        return jsonify(error='API endpoint not found', code=404), 404
    return render_template('404.html'), 404
```

---

## Extension Pattern (Lazy Two-Step Initialization)

This is the official pattern from [Factories & Extensions](https://flask.palletsprojects.com/en/stable/patterns/appfactories/#factories-extensions).

### Step 1: Create extension object at module level (no app binding)

```python
# app/extensions.py
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# These objects are NOT yet bound to any Flask app.
# They are singletons that hold the extension class, not the app-specific state.
db = SQLAlchemy()
migrate = Migrate()
```

### Step 2: Initialize in the factory

```python
# app/__init__.py (inside create_app)
def create_app():
    app = Flask(__name__)
    # ... config ...

    from app.extensions import db, migrate
    db.init_app(app)           # Binds app config to db
    migrate.init_app(app, db)  # Binds app config and db to migrate

    return app
```

### Why This Pattern?

- One extension object can serve multiple app instances (testing, multiple deployments)
- No circular imports (extensions.py doesn't import the app)
- Extensions can access `app.config` at `init_app` time
- Industry standard — every major Flask extension uses this pattern

### NEVER Do This

```python
# ❌ WRONG: Extensions bound to a specific app at import time
app = Flask(__name__)
db = SQLAlchemy(app)  # Cannot reuse db for testing

# ❌ WRONG: App imported in extensions module
from app import app
db = SQLAlchemy(app)  # Circular import nightmare
```

---

## Circular Import Prevention

Circular imports happen when module A imports module B, and module B imports module A (directly or transitively). Flask projects are especially prone to this because many modules need the `app` instance.

### The Solution: Import Inside the Factory

```python
# app/__init__.py
from flask import Flask  # ← safe at module level

def create_app():
    app = Flask(__name__)

    # ALL imports that might need `app` go INSIDE the function:
    from app.config import config_by_name  # config doesn't import app
    from app.extensions import db          # extensions doesn't import app
    from app.blueprints.users import users_bp  # blueprint imports Flask but not app

    app.register_blueprint(users_bp)
    return app
```

### Rules to Prevent Circular Imports

1. `config.py` — NEVER imports `app` or `create_app`. Only defines classes.
2. `extensions.py` — NEVER imports `app` or `create_app`. Only defines extension objects.
3. `blueprints/*.py` — Use `current_app`, `g`, `request`, `session` proxies. NEVER import `app`.
4. `services/*.py` — Use `current_app` if config is needed. NEVER use `request` (that's the view's job).
5. `errors.py` — Receives `app` as a parameter. Does NOT import it.

### Always Use Proxies, Never the App Object

```python
# ✅ CORRECT
from flask import current_app
secret = current_app.config['SECRET_KEY']

# ❌ WRONG
from app import app  # circular import!
secret = app.config['SECRET_KEY']
```
