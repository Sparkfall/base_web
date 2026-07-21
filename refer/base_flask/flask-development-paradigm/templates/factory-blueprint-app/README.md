# Factory Blueprint App

A medium-sized Flask application demonstrating the application factory pattern, blueprints, configuration management, error handling, security headers, and testing.

## Project Structure

```
factory-blueprint-app/
├── pyproject.toml
├── README.md
├── app/
│   ├── __init__.py            # create_app() factory
│   ├── config.py              # Configuration classes
│   ├── extensions.py          # Extension instances (no app binding)
│   ├── errors.py              # Error handler registration
│   ├── security.py            # Security headers
│   ├── cli.py                 # Custom CLI commands
│   ├── blueprints/
│   │   ├── __init__.py
│   │   └── health.py          # Health check blueprint
│   └── services/
│       └── health_service.py  # Business logic layer
└── tests/
    ├── conftest.py            # pytest fixtures
    ├── test_factory.py        # Factory tests
    └── test_health.py         # Health endpoint tests
```

## Quick Start

### 1. Set up environment
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Run the application
```bash
flask --app app run --debug
```

### 3. Test the endpoints
```bash
# Health check
curl http://127.0.0.1:5000/health

# CLI command
flask --app app health-check
```

### 4. Run tests
```bash
python -m pytest
python -m pytest --cov=app  # with coverage
```

## Key Patterns Demonstrated

- **Application Factory** (`create_app()`) — the canonical Flask pattern
- **Blueprints** — business-domain organization with URL prefixes
- **Configuration Classes** — Base/Development/Testing/Production hierarchy
- **Extension init_app Pattern** — module-level extension, factory-level init
- **Service Layer** — business logic separated from HTTP concerns
- **Error Handlers** — centralized registration with JSON responses
- **Security Headers** — after_request handler for security headers
- **CLI Commands** — custom Click commands registered in factory
- **pytest Fixtures** — app/client/runner fixtures in conftest.py

## When to Use This Template

Use this template when:
- Building a medium-sized application (3–20 routes)
- You need proper separation of concerns
- You want tests and CI-ready structure
- You're following Flask official tutorial patterns

## Next Steps

For production deployment, graduate to the `production-ready-api` template which adds:
- WSGI server config (Gunicorn/Waitress)
- Comprehensive logging
- Unified API response format
- More complete security configuration
- ProxyFix middleware
- Environment variable documentation
