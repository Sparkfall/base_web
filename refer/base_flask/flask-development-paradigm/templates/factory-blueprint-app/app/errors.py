# templates/factory-blueprint-app/app/errors.py
"""Error handlers for the Flask application."""
import logging
from flask import jsonify, request
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    """Register all error handlers on the application.

    Order: specific → generic.
    HTTPException handler catches all HTTP errors.
    Exception handler is the last-resort 500 catch-all.
    """

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'bad_request',
            'message': str(error) or 'Bad request',
            'status_code': 400,
        }), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'error': 'unauthorized',
            'message': 'Authentication required',
            'status_code': 401,
        }), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'forbidden',
            'message': 'Access denied',
            'status_code': 403,
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith('/api/'):
            return jsonify({
                'error': 'not_found',
                'message': str(error) or 'Resource not found',
                'status_code': 404,
            }), 404
        return error  # fallback to default HTML

    @app.errorhandler(405)
    def method_not_allowed(error):
        if request.path.startswith('/api/'):
            return jsonify({
                'error': 'method_not_allowed',
                'message': f'Method {request.method} not allowed for {request.path}',
                'status_code': 405,
            }), 405
        return error

    @app.errorhandler(500)
    def internal_error(error):
        logger.exception('Internal server error')
        message = 'Internal server error'
        if app.debug or app.testing:
            message = str(error)
        return jsonify({
            'error': 'internal_error',
            'message': message,
            'status_code': 500,
        }), 500

    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Convert any unregistered HTTPException to JSON."""
        return jsonify({
            'error': error.name.lower().replace(' ', '_'),
            'message': error.description,
            'status_code': error.code,
        }), error.code

    @app.errorhandler(Exception)
    def handle_unhandled(error):
        """Last-resort catch-all."""
        logger.exception('Unhandled exception')
        return jsonify({
            'error': 'internal_error',
            'message': 'An unexpected error occurred',
            'status_code': 500,
        }), 500
