# templates/factory-blueprint-app/tests/test_factory.py
"""Tests for the application factory."""


def test_app_exists(app):
    """Verify the app is created."""
    assert app is not None


def test_app_is_testing(app):
    """Verify the app is in testing mode."""
    assert app.config['TESTING'] is True
    assert app.testing is True


def test_app_has_secret_key(app):
    """Verify the app has a SECRET_KEY."""
    assert app.config['SECRET_KEY'] == 'test-key'
