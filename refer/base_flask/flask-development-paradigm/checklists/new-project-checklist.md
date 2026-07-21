# New Flask Project Checklist

Use this checklist when starting a new Flask project. Check off items as you complete them.

## Phase 1: Project Setup

- [ ] Create project directory
- [ ] Set up Python virtual environment (`.venv/`)
- [ ] Install Flask (`pip install flask`)
- [ ] Create `pyproject.toml` with project metadata and dependencies
- [ ] Initialize version control (`git init`)
- [ ] Create `.gitignore` (include: `.venv/`, `__pycache__/`, `instance/`, `.pytest_cache/`, `.coverage`, `htmlcov/`, `dist/`, `build/`, `*.egg-info/`)

## Phase 2: Choose Project Structure

- [ ] Determine project size (demo / medium / production)
- [ ] Choose appropriate structure (single file / package / factory+blueprint+services)
- [ ] Create directory layout
- [ ] Create `app/__init__.py` with `create_app()` factory function
- [ ] Create `app/config.py` with `Config`, `DevelopmentConfig`, `TestingConfig`, `ProductionConfig`

## Phase 3: Configuration

- [ ] `SECRET_KEY` loaded from environment variable (with dev fallback)
- [ ] `DEBUG` and `TESTING` flags properly set per environment
- [ ] Session cookie security configured (`SESSION_COOKIE_SECURE`, `HTTPONLY`, `SAMESITE`)
- [ ] `MAX_CONTENT_LENGTH` set
- [ ] `TRUSTED_HOSTS` configured (production)
- [ ] Environment selection via `FLASK_ENV` variable
- [ ] Instance folder configured (`instance_relative_config=True`)
- [ ] No secrets hardcoded in any config file

## Phase 4: Extensions

- [ ] Create `app/extensions.py`
- [ ] Define extension objects at module level (e.g., `db = SQLAlchemy()`)
- [ ] NO app binding at module level (NO `db = SQLAlchemy(app)`)
- [ ] Call `extension.init_app(app)` inside `create_app()`

## Phase 5: Blueprints

- [ ] Identify business domains for blueprint organization
- [ ] Create `app/blueprints/` directory with `__init__.py`
- [ ] Create one blueprint module per business domain
- [ ] Set appropriate `url_prefix` for each blueprint
- [ ] Register all blueprints in `create_app()`
- [ ] Import blueprints INSIDE `create_app()` (not at module top)

## Phase 6: Services

- [ ] Create `app/services/` directory
- [ ] Move business logic out of views into service functions/classes
- [ ] Services never import `request` or `session`
- [ ] Services use `current_app.config` if they need configuration

## Phase 7: Error Handling

- [ ] Create `app/errors.py`
- [ ] Define custom `APIException` class (for APIs)
- [ ] Create `register_error_handlers(app)` function
- [ ] Register handlers for 400, 401, 403, 404, 405, 500
- [ ] Register handler for `HTTPException` (JSON converter)
- [ ] Register handler for `Exception` (last-resort 500)
- [ ] All API error responses follow consistent JSON format

## Phase 8: Security

- [ ] Create `app/security.py`
- [ ] Define `after_request` handler for security headers
- [ ] Set `X-Content-Type-Options: nosniff`
- [ ] Set `X-Frame-Options: SAMEORIGIN`
- [ ] Set `Referrer-Policy: strict-origin-when-cross-origin`
- [ ] Set `Content-Security-Policy` (minimum: `default-src 'self'`)
- [ ] Set `Strict-Transport-Security` (production only)
- [ ] Configure `ProxyFix` if behind reverse proxy
- [ ] No debug mode enabled in production config

## Phase 9: Logging

- [ ] Create `app/logging_config.py`
- [ ] Configure logging with `dictConfig()` or `logging.basicConfig()`
- [ ] Log level configurable via `LOG_LEVEL` env var
- [ ] Do NOT log sensitive data (passwords, tokens, secrets)

## Phase 10: CLI Commands (if needed)

- [ ] Create `app/cli.py`
- [ ] Create `register_commands(app)` function
- [ ] Use Click decorators (`@app.cli.command()`)
- [ ] Commands use `current_app` rather than importing `app`

## Phase 11: API Response Helpers (for JSON APIs)

- [ ] Create `app/responses.py`
- [ ] Define `success_response(data, status_code, meta)`
- [ ] Define `error_response(message, status_code, error_code, details)`
- [ ] Define `paginated_response(items, page, per_page, total)`

## Phase 12: Testing

- [ ] Install pytest (`pip install pytest`)
- [ ] Create `tests/conftest.py` with `app`, `client`, `runner` fixtures
- [ ] `app` fixture uses factory with `TestingConfig`
- [ ] Create `tests/test_factory.py` (verify app creates correctly)
- [ ] Create test files for each blueprint
- [ ] Test happy paths AND error cases
- [ ] Test session handling if using sessions
- [ ] Test CLI commands if any
- [ ] Run tests and verify they pass

## Phase 13: Deployment Preparation

- [ ] Create `wsgi.py` entry point
- [ ] Create `gunicorn.conf.py` (Linux) or Waitress config (Windows)
- [ ] Create `.env.example` documenting all environment variables
- [ ] Create health check endpoint (`/health` or `/api/health`)
- [ ] Configure WSGI server for production (worker count, timeouts)
- [ ] Write or update `README.md` with setup and run instructions

## Phase 14: Documentation

- [ ] `README.md` includes: project description, setup, run, test, deploy instructions
- [ ] `.env.example` committed with placeholder values
- [ ] API endpoints documented (if applicable)
- [ ] Architecture decisions documented (if applicable)
