# Testing & Error Handling Reference

> **Sources:** [Testing Flask Applications](https://flask.palletsprojects.com/en/stable/testing/), [Handling Application Errors](https://flask.palletsprojects.com/en/stable/errorhandling/), [Tutorial: Tests](https://flask.palletsprojects.com/en/stable/tutorial/tests/)

## Testing (pytest + Flask)

### Fixtures (in tests/conftest.py)

```python
# tests/conftest.py
"""Shared pytest fixtures for Flask application tests."""
import os
import tempfile
import pytest
from app import create_app
from app.config import TestingConfig


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    # Create a temporary instance folder
    instance_path = tempfile.mkdtemp()

    app = create_app(test_config={
        'TESTING': True,
        'SECRET_KEY': 'test-key',
        'INSTANCE_PATH': instance_path,
    })

    # Optional: create test database tables
    # with app.app_context():
    #     db.create_all()

    yield app

    # Clean up / reset resources
    # with app.app_context():
    #     db.drop_all()
    # os.rmdir(instance_path)


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test CLI runner for the app."""
    return app.test_cli_runner()
```

### Test Client Operations

#### GET Request with Query String

```python
def test_list_items(client):
    response = client.get('/api/v1/items', query_string={'page': 1, 'per_page': 10})
    assert response.status_code == 200
    assert response.content_type == 'application/json'
    assert 'data' in response.json
```

#### POST JSON

```python
def test_create_item(client):
    response = client.post('/api/v1/items', json={
        'name': 'New Item',
        'description': 'A test item',
    })
    assert response.status_code == 201
    assert response.json['data']['name'] == 'New Item'
```

#### POST Form Data

```python
def test_form_submission(client):
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'testpass',
    })
    assert response.status_code == 302  # redirect on success
```

#### File Upload

```python
from pathlib import Path

def test_file_upload(client):
    resources = Path(__file__).parent / 'resources'
    with (resources / 'test_image.png').open('rb') as f:
        response = client.post('/upload', data={
            'file': (f, 'test_image.png', 'image/png'),
        })
    assert response.status_code == 200
```

#### Setting Headers

```python
def test_with_auth_header(client):
    response = client.get('/api/v1/me', headers={
        'Authorization': 'Bearer test-token-123',
    })
    assert response.status_code == 200
```

#### Following Redirects

```python
def test_redirect_flow(client):
    response = client.get('/old-url', follow_redirects=True)
    assert response.status_code == 200
    # Check redirect history
    assert len(response.history) == 1
    assert response.history[0].status_code == 301
    # Check final destination
    assert response.request.path == '/new-url'
```

#### Response Inspection

```python
def test_response_properties(client):
    response = client.get('/api/v1/health')

    # Status code
    assert response.status_code == 200

    # JSON body (auto-parsed)
    assert response.json['status'] == 'ok'

    # Raw bytes
    assert b'ok' in response.data

    # Text (decoded)
    assert 'ok' in response.text

    # Headers
    assert response.headers['Content-Type'] == 'application/json'
    assert response.headers['X-Content-Type-Options'] == 'nosniff'
```

### Session Testing

#### Access Session After Request

Use `with client:` to keep the context alive:

```python
from flask import session

def test_session_after_login(client):
    with client:
        response = client.post('/auth/login', json={
            'username': 'admin',
            'password': 'correct-password',
        })
        assert response.status_code == 200
        # session is still accessible inside the 'with client:' block
        assert session['user_id'] == 1
    # session is no longer accessible here
```

#### Pre-set Session Before Request

```python
from flask import session

def test_authenticated_request(client):
    with client.session_transaction() as sess:
        # Set session values without going through login
        sess['user_id'] = 1
        sess['role'] = 'admin'

    # Session is saved; now make the request
    response = client.get('/api/v1/admin/dashboard')
    assert response.status_code == 200
```

### CLI Testing

```python
def test_hello_command(runner):
    result = runner.invoke(args='hello')
    assert result.exit_code == 0
    assert 'World' in result.output

def test_command_with_options(runner):
    result = runner.invoke(args=['hello', '--name', 'Flask'])
    assert result.exit_code == 0
    assert 'Flask' in result.output

def test_command_error(runner):
    result = runner.invoke(args=['bad-command'])
    assert result.exit_code != 0
```

### Context Testing

#### Application Context

```python
def test_database_query(app):
    with app.app_context():
        # current_app, g, and database extensions are available
        from app.extensions import db
        result = db.session.execute(...)
        assert result is not None
```

#### Request Context

```python
def test_validation_function(app):
    with app.test_request_context('/items/5', method='PUT', json={'name': ''}):
        # request, session, current_app, g are all available
        from flask import request
        from app.services.item_service import validate_item

        errors = validate_item(request.json)
        assert 'name' in errors
```

#### Triggering before_request Manually

```python
def test_auth_middleware(app):
    with app.test_request_context('/api/v1/me', headers={'Authorization': 'Bearer token-123'}):
        # Manually run before_request handlers
        app.preprocess_request()

        from flask import g
        assert g.current_user is not None
        assert g.current_user.name == 'Test User'
```

### Test Organization

```
tests/
├── conftest.py          # Shared fixtures: app, client, runner
├── test_factory.py      # Factory function tests
├── test_health.py       # Health endpoint tests
├── test_api_v1.py       # API v1 endpoint tests
├── test_errors.py       # Error handler tests
├── test_cli.py          # CLI command tests
└── resources/           # Test data files (images, CSVs, etc.)
    └── test_image.png
```

**Test types:**
| Type | What it tests | Uses |
|------|--------------|------|
| Unit | Individual service functions | `app.app_context()` |
| Integration | Endpoints through the full stack | `client` fixture |
| CLI | Command-line commands | `runner` fixture |

---

## Error Handling

### HTTPException Hierarchy (Werkzeug)

Common exceptions and when they're raised:

| Exception | Code | When Raised |
|-----------|------|-------------|
| `BadRequest` | 400 | Malformed request, invalid JSON |
| `Unauthorized` | 401 | Missing or invalid authentication |
| `Forbidden` | 403 | Authenticated but not permitted |
| `NotFound` | 404 | Resource or route not found |
| `MethodNotAllowed` | 405 | Wrong HTTP method |
| `Conflict` | 409 | Duplicate resource |
| `UnprocessableEntity` | 422 | Valid syntax but semantic error |
| `TooManyRequests` | 429 | Rate limit exceeded |
| `InternalServerError` | 500 | Unhandled server error |

### Custom Business Exception (Complete Pattern)

```python
# app/errors.py
"""Application error handlers and custom exceptions."""
import logging
from flask import jsonify, current_app
from werkzeug.exceptions import HTTPException


logger = logging.getLogger(__name__)


class APIException(Exception):
    """Custom exception for API business logic errors.

    Usage:
        raise APIException('User not found', status_code=404, error_code='user_not_found')
        raise APIException('Validation failed', status_code=400, details={'field': 'email', 'reason': 'invalid'})
    """
    def __init__(self, message, status_code=400, error_code=None, details=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or 'api_error'
        self.details = details or {}

    def to_dict(self):
        return {
            'error': self.error_code,
            'message': self.message,
            'status_code': self.status_code,
            'details': self.details,
        }


def register_error_handlers(app):
    """Register all error handlers on the Flask application."""

    # ── Custom business exceptions (most specific) ──────────

    @app.errorhandler(APIException)
    def handle_api_exception(error):
        """Handle custom API business exceptions."""
        logger.warning(
            'API error: %s (code=%s, status=%d)',
            error.message, error.error_code, error.status_code
        )
        return jsonify(error.to_dict()), error.status_code

    # ── HTTP status code handlers ───────────────────────────

    @app.errorhandler(400)
    def handle_bad_request(error):
        return jsonify({
            'error': 'bad_request',
            'message': str(error) or 'Bad request',
            'status_code': 400,
            'details': {},
        }), 400

    @app.errorhandler(401)
    def handle_unauthorized(error):
        return jsonify({
            'error': 'unauthorized',
            'message': 'Authentication required',
            'status_code': 401,
            'details': {},
        }), 401

    @app.errorhandler(403)
    def handle_forbidden(error):
        return jsonify({
            'error': 'forbidden',
            'message': 'You do not have permission',
            'status_code': 403,
            'details': {},
        }), 403

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({
            'error': 'not_found',
            'message': str(error) or 'Resource not found',
            'status_code': 404,
            'details': {},
        }), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return jsonify({
            'error': 'method_not_allowed',
            'message': str(error) or 'Method not allowed',
            'status_code': 405,
            'details': {},
        }), 405

    @app.errorhandler(500)
    def handle_internal_error(error):
        logger.exception('Internal server error')
        # In production, don't expose internal error details
        message = 'Internal server error'
        if app.debug or app.testing:
            message = str(error)
        return jsonify({
            'error': 'internal_error',
            'message': message,
            'status_code': 500,
            'details': {},
        }), 500

    # ── Generic HTTPException to JSON converter ─────────────

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Convert any unhandled HTTPException to JSON."""
        return jsonify({
            'error': error.name.lower().replace(' ', '_'),
            'message': error.description,
            'status_code': error.code,
            'details': {},
        }), error.code

    # ── Last-resort Exception handler ───────────────────────

    @app.errorhandler(Exception)
    def handle_unhandled_exception(error):
        """Catch any exception not handled above.
        HTTPException subclasses skip this because
        the HTTPException handler is more specific.
        """
        logger.exception('Unhandled exception')
        # Optionally report to Sentry
        # sentry_sdk.capture_exception(error)
        return jsonify({
            'error': 'internal_error',
            'message': 'An unexpected error occurred',
            'status_code': 500,
            'details': {},
        }), 500


    return app  # allow chaining if needed
```

### Error Handler Registration Order (Critical!)

Register from **most specific** to **least specific**. Flask matches by class hierarchy:

1. **Custom business exceptions** (`APIException`) — your domain errors
2. **Specific HTTP codes** (400, 401, 403, 404, 405, 500) — common HTTP errors
3. **`werkzeug.exceptions.HTTPException`** — generic HTTP error → JSON converter
4. **`Exception`** — last resort 500 catch-all (with logging)

`Exception` handler will NOT receive `HTTPException` subclasses if an `HTTPException` handler is registered, because `HTTPException` is more specific.

### Blueprint Error Handlers: 404/405 Caveat

```python
# ❌ This will NOT catch routing-level 404s
@blog_bp.errorhandler(404)
def blog_not_found(e):
    return jsonify(error='Blog post not found'), 404

# ✅ App-level handler that routes by path prefix
@app.errorhandler(404)
def handle_404(e):
    if request.path.startswith('/api/'):
        return jsonify(error='API endpoint not found', code=404), 404
    if request.path.startswith('/blog/'):
        return jsonify(error='Blog not found', code=404), 404
    # Fallback for all other paths
    return render_template('404.html'), 404
```

Blueprint error handlers for 404/405 only fire when called via `abort()` or `raise` from within that blueprint's own view function. Routing errors happen before Flask knows which blueprint would have handled the request.

### JSON API Error Format (Standardized)

```json
{
  "error": "validation_failed",
  "message": "The request body contains invalid data.",
  "status_code": 400,
  "details": {
    "field": "email",
    "reason": "Must be a valid email address"
  }
}
```

All API error responses should follow this consistent structure:
- `error`: Machine-readable error code (snake_case)
- `message`: Human-readable description
- `status_code`: HTTP status code
- `details`: Optional object with field-level errors or additional context

### Raising Errors in Views

```python
from flask import abort

@app.route('/api/v1/users/<int:user_id>')
def get_user(user_id):
    user = UserService.get_user(user_id)
    if user is None:
        abort(404, description=f'User {user_id} not found')
    return jsonify(user.to_dict())
```

Or with custom exceptions:

```python
@app.route('/api/v1/users/<int:user_id>')
def get_user(user_id):
    user = UserService.get_user(user_id)
    if user is None:
        raise APIException(
            f'User {user_id} not found',
            status_code=404,
            error_code='user_not_found',
            details={'user_id': user_id}
        )
    return jsonify(user.to_dict())
```

### Logging in Error Handlers

```python
import logging
logger = logging.getLogger(__name__)

@app.errorhandler(500)
def handle_internal_error(error):
    # Log the full traceback
    logger.exception('Internal server error')

    # Don't log the raw error object (might contain PII)
    # Instead log structured data
    logger.error('500 error processing request', extra={
        'path': request.path,
        'method': request.method,
        'user_id': getattr(g, 'user_id', None),
    })

    return jsonify(error='Internal error'), 500
```
