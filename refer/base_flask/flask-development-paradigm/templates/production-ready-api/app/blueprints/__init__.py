# templates/production-ready-api/app/blueprints/__init__.py
"""Blueprint modules.

Each module:
  - Defines a Blueprint with a business-domain name and url_prefix
  - Contains view functions (thin — parse request → call service → return response)
  - Never contains business logic (that goes in app/services/)

Blueprints are registered in the application factory (app/__init__.py).
"""
