# templates/factory-blueprint-app/app/cli.py
"""Custom CLI commands for the Flask application."""
import click
from flask import current_app


def register_commands(app):
    """Register custom CLI commands on the application."""

    @app.cli.command('health-check')
    def health_check():
        """Run a health check from the command line."""
        click.echo('Running health check...')
        with app.app_context():
            status = current_app.config.get('CACHE_BACKEND', 'unknown')
            click.echo(f'  Cache backend: {status}')
            click.echo('  App name: ' + current_app.name)
        click.echo('Health check: OK')
