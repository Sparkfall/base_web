# templates/minimal-api/app.py
"""Minimal Flask JSON API template — Flask 3.1.x, Python 3.10+.

A minimal but correct Flask API using the application factory pattern.
Suitable for quick demos, prototypes, or microservices with ≤3 endpoints.
"""
import os
from flask import Flask, jsonify, request


def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True)

    # ── Configuration ────────────────────────────────────
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY', 'dev-key-change-me'),
        DEBUG=os.environ.get('FLASK_ENV') != 'production',
    )
    if test_config:
        app.config.from_mapping(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    # ── Routes ───────────────────────────────────────────
    @app.route('/')
    def index():
        return jsonify(
            service='minimal-flask-api',
            version='1.0.0',
            endpoints={
                'health': '/health',
                'items': '/api/items',
            },
        )

    @app.route('/health')
    def health():
        return jsonify(status='ok')

    @app.route('/api/items', methods=['GET'])
    def list_items():
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)
        items = [
            {'id': 1, 'name': 'Item one'},
            {'id': 2, 'name': 'Item two'},
        ]
        return jsonify(data=items, meta={'page': page, 'per_page': per_page})

    @app.route('/api/items', methods=['POST'])
    def create_item():
        data = request.get_json(silent=True)
        if not data:
            return jsonify(error='Request body must be valid JSON'), 400
        if 'name' not in data:
            return jsonify(error="'name' field is required"), 400
        return jsonify(data={'id': 3, 'name': data['name']}), 201

    # ── Error Handlers ───────────────────────────────────
    @app.errorhandler(404)
    def handle_404(error):
        return jsonify(error=str(error), status_code=404), 404

    @app.errorhandler(400)
    def handle_400(error):
        return jsonify(error=str(error), status_code=400), 400

    @app.errorhandler(500)
    def handle_500(error):
        return jsonify(error='Internal server error', status_code=500), 500

    return app
