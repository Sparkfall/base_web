# templates/production-ready-api/tests/test_health.py
"""Tests for health check endpoints."""


class TestBasicHealth:
    """Tests for GET /health."""

    def test_returns_200(self, client):
        response = client.get('/health/')
        assert response.status_code == 200

    def test_returns_valid_json(self, client):
        response = client.get('/health/')
        data = response.json
        assert data['success'] is True
        assert data['data']['status'] == 'ok'
        assert data['data']['service'] == 'production-flask-api'


class TestReadiness:
    """Tests for GET /health/ready."""

    def test_returns_ready(self, client):
        response = client.get('/health/ready')
        assert response.status_code == 200
        data = response.json
        assert data['data']['status'] == 'ready'
        assert 'checks' in data['data']


class TestLiveness:
    """Tests for GET /health/live."""

    def test_returns_alive(self, client):
        response = client.get('/health/live')
        assert response.status_code == 200
        data = response.json
        assert data['data']['status'] == 'alive'
