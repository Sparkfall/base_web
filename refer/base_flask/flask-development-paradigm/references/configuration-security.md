# Configuration & Security Reference

> **Sources:** [Configuration Handling](https://flask.palletsprojects.com/en/stable/config/), [Security Considerations](https://flask.palletsprojects.com/en/stable/web-security/)

## Configuration

### Class-Based Config (Complete Pattern)

```python
# app/config.py
"""Application configuration classes."""
import os
from datetime import timedelta


class Config:
    """Base configuration. Contains defaults shared by all environments."""
    # ── Security ────────────────────────────────────────────
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-me')
    SECRET_KEY_FALLBACKS = []

    # ── Debug / Testing flags ───────────────────────────────
    DEBUG = False
    TESTING = False

    # ── Session cookie security ─────────────────────────────
    SESSION_COOKIE_SECURE = True          # HTTPS only
    SESSION_COOKIE_HTTPONLY = True        # No JavaScript access
    SESSION_COOKIE_SAMESITE = 'Lax'       # CSRF protection
    PERMANENT_SESSION_LIFETIME = timedelta(days=31)

    # ── Request limits ──────────────────────────────────────
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max request body
    MAX_FORM_MEMORY_SIZE = 500_000         # 500 KB per form field
    MAX_FORM_PARTS = 1_000                 # Max form fields

    # ── Host validation ─────────────────────────────────────
    TRUSTED_HOSTS = os.environ.get('TRUSTED_HOSTS', '').split(',')

    # ── Logging ─────────────────────────────────────────────
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')


class DevelopmentConfig(Config):
    """Configuration for local development."""
    DEBUG = True
    SESSION_COOKIE_SECURE = False   # Allow HTTP on localhost
    # Lax logging for development
    LOG_LEVEL = 'DEBUG'


class TestingConfig(Config):
    """Configuration for automated tests."""
    TESTING = True
    SESSION_COOKIE_SECURE = False   # Test client uses HTTP
    # Use a fixed secret for deterministic tests
    SECRET_KEY = 'test-secret-key'
    # No request size limits in tests
    MAX_CONTENT_LENGTH = None
    # In-memory or temp storage
    DATABASE_URL = 'sqlite:///:memory:'


class ProductionConfig(Config):
    """Configuration for production deployment."""
    # Inherits all secure defaults from Config.
    # SECRET_KEY MUST be set via environment variable.
    # TRUSTED_HOSTS MUST be configured for your domain.

    @property
    def SECRET_KEY(self):
        key = os.environ.get('SECRET_KEY')
        if not key:
            raise RuntimeError(
                'SECRET_KEY environment variable must be set in production'
            )
        if key == 'dev-key-change-me':
            raise RuntimeError('Default SECRET_KEY must not be used in production')
        return key
```

### Environment Selection

```python
# In app/__init__.py create_app():
import os
from app.config import DevelopmentConfig, TestingConfig, ProductionConfig

config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)

    # Select config class by environment variable
    env = os.environ.get('FLASK_ENV', 'production')
    app.config.from_object(config_by_name[env])

    # Override with instance/deployment config
    app.config.from_pyfile('config.py', silent=True)

    # Override with test config if provided
    if test_config is not None:
        app.config.from_mapping(test_config)

    # Load environment variables with FLASK_ prefix
    app.config.from_prefixed_env()

    return app
```

### Configuration Loading Order (Critical!)

The order matters — later sources override earlier ones:

1. **Default config class** (`from_object`) — sets safe defaults
2. **Instance `config.py`** (`from_pyfile, silent=True`) — deployment-specific overrides
3. **Environment variables** (`from_prefixed_env`) — runtime overrides
4. **Test config mapping** (`from_mapping`) — only in test environment

### NEVER Hardcode

These values must **never** appear as string literals in committed code:

| Value | How to Provide It |
|-------|-------------------|
| `SECRET_KEY` | Environment variable or instance config |
| Database passwords | Environment variable (`DATABASE_URL`) |
| API keys (SendGrid, Stripe, etc.) | Environment variables |
| Email credentials | Environment variables |
| OAuth client secrets | Environment variables |
| Sentry DSN (can be in non-public config) | Environment variable |
| Encryption keys | Environment variable |
| Any credential of any kind | Environment variable or instance config |

**Even development defaults must be obviously fake:**
```python
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-me')
#                                        ^^^^^^^^^^^^^^^^^^
#                              Obviously not a production secret!
```

### Instance Folder

**Location:** Outside the application package. Deployment-specific.

```
project/
├── app/           ← version controlled
├── instance/      ← git-ignored
│   └── config.py  ← deployment secrets
└── .gitignore     ← includes instance/
```

**Usage in factory:**
```python
app = Flask(__name__, instance_relative_config=True)
app.config.from_pyfile('config.py', silent=True)
# silent=True → no error if file doesn't exist (CI, dev without secrets)
```

**Access at runtime:**
```python
# Path to instance folder
app.instance_path

# Open a file in the instance folder
with app.open_instance_resource('config.py') as f:
    ...
```

**`.gitignore`:**
```
instance/
```

---

## Security

### Debug Mode: NEVER in Production

> **Official docs:** "Do not enable debug mode when deploying in production."
> — [DEBUG config](https://flask.palletsprojects.com/en/stable/config/#DEBUG)

**Why it's dangerous:**
- The interactive debugger allows arbitrary Python code execution through the debugger PIN
- Stack traces with local variables are shown to users — leaking secrets, DB queries, file paths
- The reloader watches files — potential for file-system-based attacks

**How to enable/disable:**
```bash
# Development ONLY — use the CLI flag, NOT code
flask --app app run --debug

# Production — debug is off by default with the production config class
FLASK_ENV=production flask --app app run
```

**NEVER do this:**
```python
# ❌ WRONG: Hardcoded debug
app.config['DEBUG'] = True

# ❌ WRONG: Debug in production config
class ProductionConfig:
    DEBUG = False  # Not enough — someone might override

# ✅ CORRECT: Config sets DEBUG=False; CLI flag controls it in dev
```

### Session Cookie Security

| Setting | Default | Recommended | Notes |
|---------|---------|-------------|-------|
| `SESSION_COOKIE_SECURE` | `False` | `True` (production) | Cookies only over HTTPS. Set `False` in dev. |
| `SESSION_COOKIE_HTTPONLY` | `True` | `True` | Blocks `document.cookie` JavaScript access |
| `SESSION_COOKIE_SAMESITE` | `None` | `'Lax'` | `'Lax'`: block CSRF-prone cross-site requests. `'Strict'`: block all cross-site. |
| `SESSION_COOKIE_DOMAIN` | `None` | `None` | Not setting is MORE secure (exact domain only) |
| `SESSION_COOKIE_PATH` | `None` | `None` | Defaults to `APPLICATION_ROOT` or `/` |
| `SESSION_COOKIE_NAME` | `'session'` | `'session'` | Change only if it conflicts with another cookie |
| `PERMANENT_SESSION_LIFETIME` | 31 days | Set based on needs | Shorter = less replay risk |
| `SESSION_COOKIE_PARTITIONED` | `False` | `False` (unless in iframes) | Requires HTTPS (CHIPS). New in 3.1. |

**Production configuration:**
```python
class ProductionConfig(Config):
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour
```

### Security Headers (Complete Reference)

Every production Flask application should set these response headers:

```python
# app/security.py
from flask import Flask

def register_security(app: Flask) -> None:
    """Register security headers and middleware."""

    @app.after_request
    def set_security_headers(response):
        # HSTS: Force HTTPS for 1 year, including subdomains
        # Only set when not in debug mode (HTTPS assumption)
        if not app.debug:
            response.headers['Strict-Transport-Security'] = (
                'max-age=31536000; includeSubDomains'
            )

        # CSP: Only allow resources from same origin by default
        # Tighten this for your specific application needs
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "connect-src 'self'"
        )

        # Prevent MIME type sniffing
        response.headers['X-Content-Type-Options'] = 'nosniff'

        # Prevent clickjacking
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'

        # Limit referrer information
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        # Disable browser features you don't use
        response.headers['Permissions-Policy'] = (
            'camera=(), microphone=(), geolocation=(), '
            'payment=(), usb=(), magnetometer=(), gyroscope=()'
        )

        return response
```

| Header | Recommended Value | Purpose |
|--------|-------------------|---------|
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | Force HTTPS |
| `Content-Security-Policy` | `default-src 'self'` (minimum) | Prevent XSS, data injection |
| `X-Content-Type-Options` | `nosniff` | Prevent MIME sniffing |
| `X-Frame-Options` | `SAMEORIGIN` | Prevent clickjacking |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Limit referrer leakage |
| `Permissions-Policy` | `camera=(), microphone=(), ...` | Disable unused browser features |

### Cross-Site Request Forgery (CSRF)

> **Official docs:** "The ideal place for [CSRF protection] to happen is the form validation framework, which does not exist in Flask."
> — [Security Considerations](https://flask.palletsprojects.com/en/stable/web-security/#cross-site-request-forgery-csrf)

**Flask does NOT include CSRF protection.** You must add it:

**Option 1: Flask-WTF (recommended for forms)**
```python
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    csrf.init_app(app)
    return app
```

**Option 2: Manual token pattern for APIs**
```python
# Generate token
from secrets import token_hex
session['csrf_token'] = token_hex(32)

# Validate token on every state-changing request
if request.json.get('csrf_token') != session.get('csrf_token'):
    abort(403, 'CSRF token mismatch')
```

**When CSRF matters:** Any request that modifies server state and uses cookie-based authentication. If you use `Authorization: Bearer <token>` headers (not cookies), CSRF is not applicable for that endpoint.

### Cross-Site Scripting (XSS) Prevention

**Jinja autoescape is ON by default** — Flask configures it this way. All `{{ value }}` expressions are HTML-escaped.

**What you MUST do:**

1. **Always quote HTML attributes:**
```html
<!-- ✅ SAFE -->
<input value="{{ user_input }}">

<!-- ❌ DANGEROUS: unquoted attribute, attacker can inject: onmouseover=alert(1) -->
<input value={{ user_input }}>
```

2. **Never use `|safe` with user-supplied data:**
```html
<!-- ❌ DANGEROUS -->
{{ user_bio | safe }}
```

3. **Watch out for `javascript:` URIs in `href`:**
```html
<!-- ❌ DANGEROUS: href="javascript:alert(document.cookie)" -->
<a href="{{ user_url }}">click</a>
```
**Mitigation:** Use CSP header with `script-src 'self'` to block inline JavaScript.

4. **Use `Content-Disposition: attachment` for user uploads:**
```python
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(
        app.config['UPLOAD_FOLDER'],
        filename,
        as_attachment=True  # Forces download, not inline display
    )
```

### File Upload Security

```python
# app/config.py (ProductionConfig)
class ProductionConfig(Config):
    # Limit upload size: 16 MB
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    # Limit form field size: 500 KB
    MAX_FORM_MEMORY_SIZE = 500_000

    # Limit number of form fields: 1000
    MAX_FORM_PARTS = 1_000
```

```python
# Validate file types server-side
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        abort(400, 'No file part')
    file = request.files['file']
    if file.filename == '':
        abort(400, 'No file selected')
    if not allowed_file(file.filename):
        abort(400, 'File type not allowed')

    # Use secure_filename to prevent path traversal
    from werkzeug.utils import secure_filename
    filename = secure_filename(file.filename)
    file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    return jsonify(message='Uploaded', filename=filename)
```

### Host Header Validation

```python
class ProductionConfig(Config):
    # Only accept requests for these hosts
    TRUSTED_HOSTS = [
        'example.com',      # Exact match
        '.example.com',     # All subdomains
    ]
```

Without `TRUSTED_HOSTS`, any `Host` header is accepted, which can be used for:
- URL poisoning (generating malicious links via `url_for`)
- Cache poisoning
- Password reset email hijacking

### DoS Resource Limits

| Config Key | Default | Recommended | Purpose |
|-----------|---------|-------------|---------|
| `MAX_CONTENT_LENGTH` | `None` | `16 * 1024 * 1024` | Max request body size |
| `MAX_FORM_MEMORY_SIZE` | `500_000` | `500_000` | Max non-file form field size |
| `MAX_FORM_PARTS` | `1_000` | `1_000` | Max multipart form fields |

**Beyond Flask:**
- WSGI server: request timeouts (Gunicorn: `timeout=30`)
- Reverse proxy: rate limiting (`limit_req_zone` in Nginx)
- OS/container: CPU/memory limits

### Sensitive Data in Logs

**NEVER log:**
- Passwords, tokens, or `SECRET_KEY`
- Session data
- Personally Identifiable Information (PII)
- Credit card numbers

**Filter sensitive fields:**
```python
import logging
import re

class SensitiveDataFilter(logging.Filter):
    SENSITIVE_KEYS = {'password', 'secret', 'token', 'authorization', 'cookie'}

    def filter(self, record):
        if hasattr(record, 'msg'):
            for key in self.SENSITIVE_KEYS:
                record.msg = re.sub(
                    rf'({key}[=:]\s*)\S+',
                    r'\1[REDACTED]',
                    str(record.msg),
                    flags=re.IGNORECASE
                )
        return True

app.logger.addFilter(SensitiveDataFilter())
```

### HTTPS Enforcement

In production, always serve over HTTPS:

1. Nginx/Apache handles TLS termination
2. Redirect HTTP → HTTPS at the reverse proxy level
3. `SESSION_COOKIE_SECURE = True` prevents cookie leakage over HTTP
4. HSTS header tells browsers to always use HTTPS
5. `ProxyFix` middleware handles `X-Forwarded-Proto` for correct `url_for(_external=True)`
