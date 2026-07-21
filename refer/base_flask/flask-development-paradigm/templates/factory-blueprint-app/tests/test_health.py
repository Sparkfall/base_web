# templates/factory-blueprint-app/tests/test_health.py
"""Tests for the health check blueprint."""


def test_health_check_returns_200(client):
    """Health endpoint returns 200 OK."""
    response = client.get('/health/')
    assert response.status_code == 200


def test_health_check_json(client):
    """Health endpoint returns valid JSON with expected fields."""
    response = client.get('/health/')
    assert response.content_type == 'application/json'
    data = response.json
    assert data['status'] == 'ok'
    assert 'service' in data
    assert 'version' in data
    assert 'uptime_seconds' in data
