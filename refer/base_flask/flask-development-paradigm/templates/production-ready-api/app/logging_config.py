# templates/production-ready-api/app/logging_config.py
"""Logging configuration for production Flask applications."""
import logging
from logging.config import dictConfig
from flask import has_request_context, request


class RequestFormatter(logging.Formatter):
    """Inject request context into log records."""

    def format(self, record):
        if has_request_context():
            record.url = request.url
            record.remote_addr = request.remote_addr
            record.method = request.method
        else:
            record.url = None
            record.remote_addr = None
            record.method = None
        return super().format(record)


def configure_logging(app):
    """Configure application logging.

    Should be called early in the factory, before any logging occurs.
    """
    log_level = app.config.get('LOG_LEVEL', 'INFO')

    dictConfig({
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'default': {
                '()': 'app.logging_config.RequestFormatter',
                'format': (
                    '[%(asctime)s] %(levelname)s in %(module)s: '
                    '%(remote_addr)s %(method)s %(url)s\n'
                    '%(message)s'
                ),
            },
            'simple': {
                'format': '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
            },
        },
        'handlers': {
            'console': {
                'class': 'logging.StreamHandler',
                'stream': 'ext://sys.stdout',
                'formatter': 'default',
                'level': log_level,
            },
        },
        'root': {
            'level': log_level,
            'handlers': ['console'],
        },
    })

    # Suppress overly verbose loggers in production
    if not app.debug:
        logging.getLogger('werkzeug').setLevel(logging.WARNING)

    app.logger.info(
        'Logging configured: env=%s, level=%s',
        app.config.get('FLASK_ENV', 'production'),
        log_level,
    )
