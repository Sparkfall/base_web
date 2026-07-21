# Minimal Flask API Template

A minimal but correct Flask JSON API using the application factory pattern.
Suitable for quick demos, prototypes, or microservices with ≤3 endpoints.

## Project Structure

```
minimal-api/
├── app.py         # Application factory and all routes
└── README.md
```

## Quick Start

### 1. Set up a virtual environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
```

### 2. Install Flask

```bash
pip install flask
```

### 3. Run the application

```bash
flask --app app run --debug
```

Visit http://127.0.0.1:5000/ in your browser or use curl:

```bash
# Health check
curl http://127.0.0.1:5000/health

# List items
curl http://127.0.0.1:5000/api/items

# Create an item
curl -X POST http://127.0.0.1:5000/api/items \
  -H "Content-Type: application/json" \
  -d '{"name": "New item"}'
```

## Key Patterns Demonstrated

- Application factory (`create_app()`)
- Configuration from environment variables with development defaults
- JSON API endpoints (GET + POST)
- Request validation
- Error handlers returning JSON
- Compatible with `flask` CLI

## When to Use This Template

Use this template when:
- Building a quick demo or prototype
- Creating a single-purpose microservice with ≤3 endpoints
- Learning Flask basics
- You need something minimal to iterate on

## Limitations

This template intentionally keeps things minimal:
- No blueprint separation (all routes in one file)
- No separate config classes (uses `config.from_mapping`)
- No security headers
- No tests included
- No WSGI server config
- Not suitable for production use as-is

## Next Steps

When your project grows beyond 3 endpoints, graduate to the `factory-blueprint-app` template:

1. Move routes into blueprints in `app/blueprints/`
2. Extract config into `app/config.py` with class hierarchy
3. Add `app/extensions.py` for extension management
4. Add `tests/conftest.py` and test modules
5. Add security headers via `app/security.py`
