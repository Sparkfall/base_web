# examples/error_handler_example.py
"""Error handling patterns — Flask 3.1.x, Python 3.10+."""
import logging
from flask import Flask, jsonify, request, abort
from werkzeug.exceptions import HTTPException


logger = logging.getLogger(__name__)


# ── Custom Business Exception ───────────────────────────────

class InvalidAPIUsage(Exception):
    """Custom exception for API business logic errors.

    Usage:
        raise InvalidAPIUsage('User not found', status_code=404)
        raise InvalidAPIUsage('Already exists', status_code=409, error_code='conflict')
    """
    def __init__(self, message, status_code=400, error_code=None, payload=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or 'api_error'
        self.payload = payload or {}

    def to_dict(self):
        result = dict(self.payload)
        result.update({
            'error': self.error_code,
            'message': self.message,
            'status_code': self.status_code,
        })
        return result


# ── Error Handler Registration ─────────────────────────────

def register_error_handlers(app: Flask) -> None:
    """Register all error handlers on the Flask application.

    Order matters: most specific → least specific.
    """

    # 1. Custom business exceptions (most specific)
    @app.errorhandler(InvalidAPIUsage)
    def handle_invalid_api_usage(error):
        logger.warning(
            'API error: %s (code=%s, status=%d)',
            error.message, error.error_code, error.status_code,
        )
        return jsonify(error.to_dict()), error.status_code

    # 2. HTTP status code handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'bad_request',
            'message': error.description or 'The request was malformed.',
            'status_code': 400,
        }), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'error': 'unauthorized',
            'message': 'Authentication is required.',
            'status_code': 401,
        }), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'forbidden',
            'message': 'You do not have permission.',
            'status_code': 403,
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        # Route JSON API errors vs HTML errors based on path
        if request.path.startswith('/api/'):
            return jsonify({
                'error': 'not_found',
                'message': error.description or 'The resource was not found.',
                'status_code': 404,
            }), 404
        return error  # fallback to default HTML

    @app.errorhandler(405)
    def method_not_allowed(error):
        if request.path.startswith('/api/'):
            return jsonify({
                'error': 'method_not_allowed',
                'message': f'Method {request.method} not allowed.',
                'status_code': 405,
            }), 405
        return error

    @app.errorhandler(500)
    def internal_server_error(error):
        logger.exception('Internal server error')
        # In production, don't leak error details
        message = 'An unexpected error occurred.'
        if app.debug or app.testing:
            message = str(error)
        return jsonify({
            'error': 'internal_error',
            'message': message,
            'status_code': 500,
        }), 500

    # 3. Generic HTTPException → JSON converter
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Convert any unregistered HTTPException to JSON."""
        return jsonify({
            'error': error.name.lower().replace(' ', '_'),
            'message': error.description,
            'status_code': error.code,
        }), error.code

    # 4. Last-resort catch-all
    @app.errorhandler(Exception)
    def handle_unhandled_exception(error):
        """Catch any exception not covered above.
        HTTPException subclasses skip this (more specific handler exists).
        """
        logger.exception('Unhandled exception: %s', error)
        return jsonify({
            'error': 'internal_error',
            'message': 'An unexpected error occurred.',
            'status_code': 500,
        }), 500


# ── Example App Using These Handlers ────────────────────────

def create_app():
    app = Flask(__name__)
    app.config['TESTING'] = True
    register_error_handlers(app)

    @app.route('/api/v1/resources/<int:resource_id>')
    def get_resource(resource_id):
        if resource_id == 0:
            raise InvalidAPIUsage(
                'Resource ID must be positive',
                status_code=422,
                error_code='invalid_resource_id',
                payload={'resource_id': resource_id},
            )
        if resource_id == 999:
            abort(404, description=f'Resource {resource_id} not found')
        return jsonify(data={'id': resource_id, 'name': 'example'})

    @app.route('/api/v1/resources', methods=['POST'])
    def create_resource():
        data = request.get_json(silent=True)
        if not data:
            raise InvalidAPIUsage(
                'Request body must be valid JSON',
                error_code='invalid_json',
            )
        if 'name' not in data:
            raise InvalidAPIUsage(
                '"name" field is required',
                error_code='validation_error',
                payload={'missing_fields': ['name']},
            )
        return jsonify(data={'id': 1, 'name': data['name']}), 201

    @app.route('/api/v1/crash')
    def crash():
        """Deliberately raise to test 500 handler."""
        raise RuntimeError('Something went wrong!')

    return app


# ── Testing the Error Handlers ──────────────────────────────

def test_error_handlers():
    """Manual verification (run: python error_handler_example.py)"""
    app = create_app()
    client = app.test_client()

    # Test 404
    resp = client.get('/api/v1/nonexistent')
    print(f'404: {resp.status_code} → {resp.json}')

    # Test 422 (custom)
    resp = client.get('/api/v1/resources/0')
    print(f'422: {resp.status_code} → {resp.json}')

    # Test validation error
    resp = client.post('/api/v1/resources', json={})
    print(f'400 validation: {resp.status_code} → {resp.json}')

    # Test 500
    resp = client.get('/api/v1/crash')
    print(f'500: {resp.status_code} → {resp.json}')

    print('All error handler tests completed.')


if __name__ == '__main__':
    test_error_handlers()
