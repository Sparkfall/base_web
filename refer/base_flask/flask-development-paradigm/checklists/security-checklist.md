# Flask Security Checklist

A comprehensive security review checklist for Flask applications. Based on [Flask Security Considerations](https://flask.palletsprojects.com/en/stable/web-security/).

## Debug Mode

- [ ] `DEBUG = False` in production configuration
- [ ] `TESTING = False` in production configuration
- [ ] Debug mode enabled only via `flask --debug` CLI flag, never hardcoded
- [ ] `PROPAGATE_EXCEPTIONS` not set to `True` in production

## Secret Key Management

- [ ] `SECRET_KEY` set from environment variable (never in version control)
- [ ] `SECRET_KEY` is a strong random value (use `secrets.token_hex(32)`)
- [ ] Development default secret is obviously fake (e.g., `'dev-key-change-me'`)
- [ ] `SECRET_KEY_FALLBACKS` configured for key rotation (Flask 3.1+)
- [ ] Old fallback keys are removed after rotation period
- [ ] `.env` file is git-ignored

## Session Cookie Security

- [ ] `SESSION_COOKIE_SECURE = True` in production (HTTPS only)
- [ ] `SESSION_COOKIE_SECURE = False` only in dev/testing
- [ ] `SESSION_COOKIE_HTTPONLY = True` (no JavaScript access)
- [ ] `SESSION_COOKIE_SAMESITE = 'Lax'` (minimum; `'Strict'` if possible)
- [ ] `SESSION_COOKIE_DOMAIN` is not unnecessarily broad
- [ ] `SESSION_COOKIE_NAME` doesn't conflict with other applications
- [ ] `PERMANENT_SESSION_LIFETIME` set to appropriate value
- [ ] Session is cleared on login (`session.clear()` before setting new data)
- [ ] `session.permanent = True` set for persistent sessions

## Security Headers

- [ ] **HSTS:** `Strict-Transport-Security: max-age=31536000; includeSubDomains` (production)
- [ ] **CSP:** `Content-Security-Policy` configured (minimum: `default-src 'self'`)
  - [ ] No `'unsafe-inline'` for `script-src` (use nonces or hashes if needed)
  - [ ] No `'unsafe-eval'` unless absolutely required
- [ ] **X-Content-Type-Options:** `nosniff`
- [ ] **X-Frame-Options:** `SAMEORIGIN` (or `DENY` if no framing needed)
- [ ] **Referrer-Policy:** `strict-origin-when-cross-origin`
- [ ] **Permissions-Policy:** restrict unused features (`camera=(), microphone=()`)
- [ ] Headers set via `@app.after_request` or middleware
- [ ] Headers verified on all response types (200, 302, 404, 500)

## Host Header Validation

- [ ] `TRUSTED_HOSTS` configured with allowed domains in production
- [ ] Uses exact match (`example.com`) or dot-prefix pattern (`.example.com`)
- [ ] `ProxyFix` middleware configured with correct trust levels
- [ ] Nginx/Apache also validates `Host` header

## CSRF Protection

- [ ] CSRF protection mechanism in place for all state-changing operations
- [ ] Options: Flask-WTF `CSRFProtect`, WTForms, or manual token pattern
- [ ] CSRF tokens in forms and XHR/fetch requests
- [ ] CSRF exemption only for specific, reviewed endpoints (e.g., webhooks, APIs using Bearer tokens)
- [ ] API endpoints using `Authorization` header (not cookies) don't need CSRF

## XSS Prevention

- [ ] Jinja autoescape is enabled (Flask default -- verify)
- [ ] All HTML attributes are quoted in templates
- [ ] `|safe` filter NOT used with user-supplied data
- [ ] `Markup()` NOT called on user-supplied data
- [ ] `javascript:` URIs in `href` filtered or blocked (CSP helps)
- [ ] Uploaded files served with `Content-Disposition: attachment`
- [ ] JSON responses use correct `Content-Type: application/json`

## File Upload Security

- [ ] `MAX_CONTENT_LENGTH` set to reasonable limit (e.g., 16 MB)
- [ ] `MAX_FORM_MEMORY_SIZE` at default (500 KB) or explicitly set
- [ ] `MAX_FORM_PARTS` at default (1000) or explicitly set
- [ ] File types validated server-side (extension AND magic bytes)
- [ ] `werkzeug.utils.secure_filename()` used to sanitize filenames
- [ ] Files stored outside web root or served with attachment disposition
- [ ] Uploaded files not executable by the web server
- [ ] Virus scanning considered for user uploads (if applicable)

## Request Size Limits (DoS)

- [ ] `MAX_CONTENT_LENGTH` explicitly set (not `None`)
- [ ] `MAX_FORM_MEMORY_SIZE` configured (default 500 KB)
- [ ] `MAX_FORM_PARTS` configured (default 1000)
- [ ] WSGI server timeout configured (Gunicorn: `timeout=30`)
- [ ] Reverse proxy has request size limits and rate limiting
- [ ] Worker count appropriate for expected load

## Authentication & Authorization

- [ ] Passwords hashed with strong algorithm (bcrypt, argon2)
- [ ] Login rate limiting to prevent brute force
- [ ] Account lockout after repeated failures (optional but recommended)
- [ ] Authorization checked on every protected endpoint
- [ ] No authentication credentials in URLs (use headers or body)

## HTTPS

- [ ] HTTPS enforced in production (reverse proxy redirects HTTP -> HTTPS)
- [ ] TLS certificate valid and auto-renewing (Certbot/Let's Encrypt)
- [ ] Modern TLS configuration (TLS 1.2+, strong ciphers)
- [ ] HSTS header set with long max-age

## Logging

- [ ] No sensitive data logged (passwords, tokens, `SECRET_KEY`, PII)
- [ ] Sensitive data filter applied to log handlers
- [ ] Log level appropriate for production (INFO or WARNING, not DEBUG)
- [ ] Logs written to file or aggregator (not just stdout)
- [ ] Error logs include request context (URL, method, user ID) but not body

## Error Handling

- [ ] 500 errors don't expose stack traces or internal details to users
- [ ] Custom error pages for HTML; JSON errors for API
- [ ] Unhandled exceptions are logged with full traceback
- [ ] Error monitoring service configured (Sentry)

## Dependencies

- [ ] All dependencies are up to date (check with `pip list --outdated`)
- [ ] Dependencies pinned to exact versions in production
- [ ] No known vulnerabilities in dependencies
- [ ] Flask and Werkzeug security advisories monitored

## Data Protection

- [ ] Database access uses parameterized queries (SQLAlchemy ORM handles this)
- [ ] No raw SQL with string formatting
- [ ] CORS configured to restrict origins (if using cross-origin requests)
- [ ] API rate limiting considered for public endpoints
- [ ] Sensitive API responses don't include unnecessary data
