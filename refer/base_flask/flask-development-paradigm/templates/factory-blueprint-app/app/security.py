# templates/factory-blueprint-app/app/security.py
"""Security configuration for the Flask application."""


def register_security(app):
    """Register security headers and middleware."""

    @app.after_request
    def set_security_headers(response):
        """Set security headers on every response."""
        # HSTS — HTTPS enforcement (production only)
        if not app.debug:
            response.headers['Strict-Transport-Security'] = (
                'max-age=31536000; includeSubDomains'
            )

        # CSP — restrict resource loading
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'"
        )

        # Prevent MIME type sniffing
        response.headers['X-Content-Type-Options'] = 'nosniff'

        # Prevent clickjacking
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'

        # Limit referrer information
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        # Disable unused browser features
        response.headers['Permissions-Policy'] = (
            'camera=(), microphone=(), geolocation=()'
        )

        return response
