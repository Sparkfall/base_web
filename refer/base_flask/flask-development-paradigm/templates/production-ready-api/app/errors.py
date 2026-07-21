# templates/production-ready-api/app/errors.py
"""Error handlers and custom exceptions for the production API."""
import logging
from flask import jsonify, request
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


class APIException(Exception):
    """Custom exception for API business logic errors.

    Usage:
        raise APIException('User not found', status_code=404, error_code='user_not_found')
        raise APIException('Validation failed', status_code=400, details={'email': 'invalid'})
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
    """Register all error handlers on the Flask application.

    Order matters: register from most specific to least specific.
    """

    @app.errorhandler(APIException)
    def handle_api_exception(error):
        logger.warning(
            'API error: %s (code=%s, status=%d)',
            error.message, error.error_code, error.status_code,
        )
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'bad_request',
            'message': str(error) or 'The request was malformed.',
            'status_code': 400,
            'details': {},
        }), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'error': 'unauthorized',
            'message': 'Authentication is required.',
            'status_code': 401,
            'details': {},
        }), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'forbidden',
            'message': 'You do not have permission to access this resource.',
            'status_code': 403,
            'details': {},
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith('/api/'):
            return jsonify({
                'error': 'not_found',
                'message': str(error) or 'The requested resource was not found.',
                'status_code': 404,
                'details': {},
            }), 404
        return error

    @app.errorhandler(405)
    def method_not_allowed(error):
        if request.path.startswith('/api/'):
            return jsonify({
                'error': 'method_not_allowed',
                'message': f'The {request.method} method is not allowed for this endpoint.',
                'status_code': 405,
                'details': {},
            }), 405
        return error

    @app.errorhandler(500)
    def internal_error(error):
        logger.exception('Internal server error')
        message = 'An unexpected error occurred.'
        if app.debug or app.testing:
            message = str(error)
        return jsonify({
            'error': 'internal_error',
            'message': message,
            'status_code': 500,
            'details': {},
        }), 500

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Convert any unregistered HTTPException to a JSON response."""
        return jsonify({
            'error': error.name.lower().replace(' ', '_'),
            'message': error.description,
            'status_code': error.code,
            'details': {},
        }), error.code

    @app.errorhandler(Exception)
    def handle_unhandled(error):
        """Last-resort handler for any exception not caught above."""
        logger.exception('Unhandled exception')
        if app.config.get('SENTRY_DSN'):
            try:
                import sentry_sdk
                sentry_sdk.capture_exception(error)
            except Exception:
                pass
        return jsonify({
            'error': 'internal_error',
            'message': 'An unexpected error occurred.',
            'status_code': 500,
            'details': {},
        }), 500
