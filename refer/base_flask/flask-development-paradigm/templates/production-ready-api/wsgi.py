# templates/production-ready-api/wsgi.py
"""WSGI entry point for production deployment.

Usage:
    gunicorn wsgi:app
    waitress-serve wsgi:app
"""
from app import create_app

app = create_app()
