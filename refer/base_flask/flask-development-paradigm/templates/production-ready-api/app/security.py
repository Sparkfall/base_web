# templates/production-ready-api/app/security.py
"""Security configuration — headers, CORS, and middleware."""


def register_security(app):
    """Register security headers and middleware on the application."""

    @app.after_request
    def set_security_headers(response):
        """Set comprehensive security headers on every response."""

        # ── HSTS: Force HTTPS for 1 year ──────────────────
        if not app.debug and not app.testing:
            response.headers['Strict-Transport-Security'] = (
                'max-age=31536000; includeSubDomains'
            )

        # ── CSP: Restrict resource sources ────────────────
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )

        # ── Prevent MIME type sniffing ────────────────────
        response.headers['X-Content-Type-Options'] = 'nosniff'

        # ── Prevent clickjacking ──────────────────────────
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'

        # ── Limit referrer information ────────────────────
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        # ── Disable unused browser features ───────────────
        response.headers['Permissions-Policy'] = (
            'camera=(), microphone=(), geolocation=(), '
            'payment=(), usb=(), magnetometer=(), gyroscope=()'
        )

        # ── Remove server identity header ─────────────────
        response.headers['Server'] = ''

        return response
