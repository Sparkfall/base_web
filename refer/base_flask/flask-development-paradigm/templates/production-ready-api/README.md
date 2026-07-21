# Production-Ready Flask API

A production-grade Flask REST API with the application factory pattern, blueprints, comprehensive security, logging, error handling, and deployment configuration.

## Architecture

```
Client → Nginx (HTTPS, static files) → Gunicorn (WSGI) → Flask App
                                                              ├── Blueprints (routes)
                                                              ├── Services (business logic)
                                                              ├── Error handlers
                                                              └── Security middleware
```

## Project Structure

```
production-ready-api/
├── pyproject.toml              # Project metadata and dependencies
├── wsgi.py                     # WSGI entry point
├── gunicorn.conf.py            # Production server config
├── .env.example                # Environment variable template
├── README.md
├── app/
│   ├── __init__.py             # create_app() factory
│   ├── config.py               # Configuration classes
│   ├── extensions.py           # Extension instances
│   ├── errors.py               # Error handlers + APIException
│   ├── logging_config.py       # Logging setup
│   ├── security.py             # Security headers
│   ├── responses.py            # Unified API responses
│   ├── blueprints/
│   │   ├── __init__.py
│   │   ├── health.py           # Health check endpoints
│   │   └── api_v1.py           # API v1 endpoints (CRUD example)
│   └── services/
│       └── example_service.py  # Business logic layer
└── tests/
    ├── conftest.py             # pytest fixtures
    ├── test_health.py
    ├── test_errors.py
    └── test_api_v1.py
```

## Quick Start (Development)

```bash
# 1. Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# 2. Install
pip install -e ".[dev]"

# 3. Set environment
export FLASK_ENV=development  # or $env:FLASK_ENV=development on Windows

# 4. Run
flask --app app run --debug
```

## Running Tests

```bash
python -m pytest
python -m pytest --cov=app --cov-report=html
```

## Production Deployment

### 1. Set environment variables

```bash
export FLASK_ENV=production
export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex())')
export TRUSTED_HOSTS=yourdomain.com,.yourdomain.com
```

### 2. Run with Gunicorn (Linux)

```bash
gunicorn -c gunicorn.conf.py
```

### 3. Run with Waitress (Windows)

```bash
waitress-serve --host 0.0.0.0 --port 8000 wsgi:app
```

### 4. Behind Nginx

See [Flask Deploying to Production docs](https://flask.palletsprojects.com/en/stable/deploying/).

## Key Features

- **Application Factory** — `create_app()` with test_config support
- **Blueprints** — Business-domain organization with URL prefixes
- **Configuration** — Class hierarchy (Config/Development/Testing/Production)
- **Security Headers** — HSTS, CSP, X-Content-Type-Options, X-Frame-Options, etc.
- **ProxyFix** — Correct URL generation behind reverse proxy
- **Error Handling** — Custom APIException + JSON error responses
- **Logging** — dictConfig with request context injection
- **Unified Responses** — success_response(), error_response(), paginated_response()
- **Health Checks** — Basic, readiness, and liveness endpoints
- **Tests** — pytest fixtures with comprehensive test coverage

## Environment Variables

See `.env.example` for the complete list.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `FLASK_ENV` | No | `production` | Environment: development, testing, production |
| `SECRET_KEY` | Yes (prod) | dev-default | Flask secret key |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `PORT` | No | `8000` | Server port |
| `TRUSTED_HOSTS` | Yes (prod) | — | Comma-separated trusted hostnames |
| `SENTRY_DSN` | No | — | Sentry error monitoring DSN |
