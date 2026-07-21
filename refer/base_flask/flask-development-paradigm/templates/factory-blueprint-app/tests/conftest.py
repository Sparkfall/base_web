# templates/factory-blueprint-app/tests/conftest.py
"""Shared pytest fixtures for the Flask application."""
import tempfile
import pytest
from app import create_app
from app.config import TestingConfig


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    instance_path = tempfile.mkdtemp()
    app = create_app(test_config={
        'TESTING': True,
        'SECRET_KEY': 'test-key',
        'INSTANCE_PATH': instance_path,
    })
    yield app


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test CLI runner for the app."""
    return app.test_cli_runner()
