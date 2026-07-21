# examples/test_client_example.py
"""Testing patterns example — Flask 3.1.x, pytest, Python 3.10+."""
import os
import tempfile

import pytest
from flask import Flask, jsonify, request, session


# ── Test Application (minimal factory for examples) ──────────

def create_app(test_config=None):
    """Minimal app factory for demonstrating test patterns."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='test-key',
        TESTING=True,
    )
    if test_config:
        app.config.from_mapping(test_config)

    @app.route('/api/health')
    def health():
        return jsonify(status='ok')

    @app.route('/api/echo', methods=['POST'])
    def echo():
        data = request.get_json(silent=True)
        return jsonify(data), 201

    @app.route('/api/secure')
    def secure():
        user = session.get('user_id')
        if not user:
            return jsonify(error='unauthorized'), 401
        return jsonify(user_id=user)

    @app.route('/login', methods=['POST'])
    def login():
        session['user_id'] = request.form.get('username', 'testuser')
        return jsonify(ok=True)

    @app.route('/redirect-me')
    def redirect_me():
        from flask import redirect
        return redirect('/api/health')

    @app.errorhandler(404)
    def not_found(error):
        return jsonify(error=str(error)), 404

    import click
    @app.cli.command('greet')
    @click.option('--name', default='World')
    def greet(name):
        click.echo(f'Hello, {name}!')

    return app


# ── Fixtures ────────────────────────────────────────────────

@pytest.fixture
def app():
    """Create app with temporary instance folder."""
    instance_path = tempfile.mkdtemp()
    app = create_app({'INSTANCE_PATH': instance_path})
    yield app


@pytest.fixture
def client(app):
    """Test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI runner."""
    return app.test_cli_runner()


# ── Tests ───────────────────────────────────────────────────

class TestBasicRequests:
    """Basic request testing patterns."""

    def test_get_request(self, client):
        """Test a simple GET request."""
        response = client.get('/api/health')
        assert response.status_code == 200
        assert response.content_type == 'application/json'
        assert response.json == {'status': 'ok'}

    def test_get_with_query_string(self, client):
        """Test GET with query parameters."""
        response = client.get('/api/health', query_string={'verbose': 'true'})
        assert response.status_code == 200

    def test_post_json(self, client):
        """Test POST with JSON body."""
        payload = {'name': 'test', 'value': 42}
        response = client.post('/api/echo', json=payload)
        assert response.status_code == 201
        assert response.json == payload

    def test_with_headers(self, client):
        """Test request with custom headers."""
        response = client.get('/api/health', headers={
            'X-Request-ID': 'test-123',
            'Accept': 'application/json',
        })
        assert response.status_code == 200


class TestSessionHandling:
    """Session testing patterns."""

    def test_access_session_after_request(self, client):
        """Session persists inside 'with client:' block."""
        with client:
            client.post('/login', data={'username': 'testuser'})
            assert session.get('user_id') == 'testuser'

    def test_preset_session(self, client):
        """Set session values via session_transaction before request."""
        with client.session_transaction() as sess:
            sess['user_id'] = 'preloaded-user'

        response = client.get('/api/secure')
        assert response.status_code == 200
        assert response.json['user_id'] == 'preloaded-user'

    def test_unauthenticated(self, client):
        """Access protected route without session."""
        response = client.get('/api/secure')
        assert response.status_code == 401


class TestRedirects:
    """Redirect testing patterns."""

    def test_follow_redirect(self, client):
        """Follow redirect and inspect history."""
        response = client.get('/redirect-me', follow_redirects=True)
        assert response.status_code == 200
        assert response.json == {'status': 'ok'}
        assert len(response.history) == 1
        assert response.history[0].status_code == 302

    def test_no_follow_redirect(self, client):
        """Don't follow redirect — inspect the 302."""
        response = client.get('/redirect-me')
        assert response.status_code == 302


class TestErrorResponses:
    """Error response testing."""

    def test_404(self, client):
        """Test 404 Not Found response."""
        response = client.get('/nonexistent')
        assert response.status_code == 404
        assert 'error' in response.json

    def test_invalid_json(self, client):
        """Test sending invalid JSON to an endpoint."""
        response = client.post(
            '/api/echo',
            data='not-json',
            content_type='application/json',
        )
        assert response.status_code == 400


class TestCLICommands:
    """CLI command testing patterns."""

    def test_cli_command(self, runner):
        """Test a CLI command with default arguments."""
        result = runner.invoke(args='greet')
        assert result.exit_code == 0
        assert 'Hello, World!' in result.output

    def test_cli_command_with_option(self, runner):
        """Test a CLI command with custom options."""
        result = runner.invoke(args=['greet', '--name', 'Flask'])
        assert result.exit_code == 0
        assert 'Hello, Flask!' in result.output


class TestContextManagement:
    """Context testing patterns."""

    def test_app_context(self, app):
        """Test code that needs application context."""
        from flask import current_app
        with app.app_context():
            assert current_app.config['TESTING'] is True

    def test_request_context(self, app):
        """Test code that needs request context."""
        with app.test_request_context('/api/health', method='GET'):
            from flask import request
            assert request.path == '/api/health'
            assert request.method == 'GET'

    def test_request_context_with_data(self, app):
        """Test request context with body data."""
        with app.test_request_context('/api/echo', method='POST', json={'key': 'val'}):
            from flask import request
            assert request.json == {'key': 'val'}
