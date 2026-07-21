# examples/security_headers_example.py
"""Security headers configuration — Flask 3.1.x, Python 3.10+."""
import os
from flask import Flask, jsonify, request, session, redirect, url_for
from werkzeug.middleware.proxy_fix import ProxyFix


def create_app():
    """Create Flask app with full security configuration."""
    app = Flask(__name__, instance_relative_config=True)

    # ── Security Configuration ───────────────────────────
    is_production = os.environ.get('FLASK_ENV', 'production') == 'production'

    app.config.update(
        # Core security
        SECRET_KEY=os.environ.get('SECRET_KEY', 'change-me-in-production'),
        DEBUG=not is_production,

        # Session cookie security
        SESSION_COOKIE_SECURE=is_production,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        PERMANENT_SESSION_LIFETIME=3600,  # 1 hour

        # Host validation
        TRUSTED_HOSTS=os.environ.get('TRUSTED_HOSTS', '').split(',') if is_production else [],

        # Request size limits (DoS protection)
        MAX_CONTENT_LENGTH=16 * 1024 * 1024,   # 16 MB
    )

    # ── ProxyFix (when behind reverse proxy) ─────────────
    if is_production:
        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=1,
            x_proto=1,
            x_host=1,
            x_prefix=1,
        )

    # ── Security Headers ─────────────────────────────────
    @app.after_request
    def set_security_headers(response):
        """Set security headers on every response."""

        # HSTS — force HTTPS for 1 year
        if is_production:
            response.headers['Strict-Transport-Security'] = (
                'max-age=31536000; includeSubDomains'
            )

        # CSP — restrict resource sources
        csp_parts = [
            "default-src 'self'",
            "script-src 'self'",
            "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data:",
            "font-src 'self'",
            "connect-src 'self'",
            "frame-ancestors 'none'",
            "base-uri 'self'",
            "form-action 'self'",
        ]
        response.headers['Content-Security-Policy'] = '; '.join(csp_parts)

        # Prevent MIME type sniffing
        response.headers['X-Content-Type-Options'] = 'nosniff'

        # Prevent clickjacking
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'

        # Limit referrer information
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        # Disable browser features not used
        response.headers['Permissions-Policy'] = (
            'camera=(), microphone=(), geolocation=(), '
            'payment=(), usb=(), magnetometer=(), gyroscope=()'
        )

        return response

    # ── Routes ───────────────────────────────────────────

    @app.route('/api/health')
    def health():
        return jsonify(status='ok')

    @app.route('/login', methods=['POST'])
    def login():
        """Demonstrate secure cookie setting."""
        username = request.form.get('username', 'user')
        session.clear()
        session['user'] = username
        session.permanent = True  # Uses PERMANENT_SESSION_LIFETIME

        resp = jsonify(message=f'Logged in as {username}')
        # Set an additional secure cookie
        resp.set_cookie(
            'preferences',
            'theme=dark',
            secure=is_production,
            httponly=True,
            samesite='Lax',
            max_age=86400,  # 24 hours
        )
        return resp

    return app


# ── Security Checklist Verification ─────────────────────────

def verify_security_headers():
    """Verify that security headers are set correctly."""
    app = create_app()
    client = app.test_client()
    response = client.get('/api/health')

    print('=== Security Header Verification ===')
    headers = {
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'Content-Security-Policy': "default-src 'self'",
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'SAMEORIGIN',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'Permissions-Policy': 'camera=()',
    }

    for header, expected_part in headers.items():
        actual = response.headers.get(header, 'NOT SET')
        status = '✓' if expected_part in actual else '✗'
        print(f'  {status} {header}: {actual[:80]}...' if len(actual) > 80 else f'  {status} {header}: {actual}')

    print()
    print('Session cookie config:')
    print(f'  SESSION_COOKIE_SECURE: {app.config["SESSION_COOKIE_SECURE"]}')
    print(f'  SESSION_COOKIE_HTTPONLY: {app.config["SESSION_COOKIE_HTTPONLY"]}')
    print(f'  SESSION_COOKIE_SAMESITE: {app.config["SESSION_COOKIE_SAMESITE"]}')
    print(f'  MAX_CONTENT_LENGTH: {app.config["MAX_CONTENT_LENGTH"]}')


if __name__ == '__main__':
    verify_security_headers()
