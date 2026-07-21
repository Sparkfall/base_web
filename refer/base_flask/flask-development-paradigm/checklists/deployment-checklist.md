# Flask Deployment Checklist

Use this checklist when deploying a Flask application to production. Based on [Deploying to Production](https://flask.palletsprojects.com/en/stable/deploying/).

## Pre-Deployment Verification

- [ ] All tests pass: `python -m pytest`
- [ ] Code is committed and tagged with version
- [ ] `DEBUG = False` verified in production config
- [ ] `TESTING = False` verified in production config
- [ ] `SECRET_KEY` is set via environment (not in code or default)
- [ ] All security headers verified on test responses
- [ ] Health check endpoint returns 200
- [ ] Database migrations are prepared and tested
- [ ] No remaining development-only code or debug prints

## Environment Configuration

- [ ] `FLASK_ENV=production` set on the server
- [ ] All environment variables configured:
  - [ ] `SECRET_KEY`
  - [ ] `DATABASE_URL` (if applicable)
  - [ ] `SENTRY_DSN` (if applicable)
  - [ ] `TRUSTED_HOSTS`
  - [ ] Any API keys or credentials
- [ ] `.env.example` is up to date with all required variables
- [ ] Real `.env` file is NOT in version control
- [ ] Instance folder exists with production `config.py` (if used)

## WSGI Server

- [ ] Gunicorn (Linux) or Waitress (Windows) installed
- [ ] `gunicorn.conf.py` configured with:
  - [ ] `bind` set to appropriate address/port
  - [ ] `workers` = (2 * CPU cores) + 1
  - [ ] `worker_class` appropriate (sync, gevent, etc.)
  - [ ] `timeout` set (e.g., 30 seconds)
  - [ ] `loglevel` set to `'info'`
  - [ ] `preload_app = True` (optional, improves memory)
- [ ] WSGI server tested locally before deploying
- [ ] `wsgi.py` entry point uses factory: `app = create_app()`

## Reverse Proxy (Nginx/Apache)

- [ ] Reverse proxy installed and configured
- [ ] Static files served directly by reverse proxy (not Flask)
- [ ] `client_max_body_size` matches `MAX_CONTENT_LENGTH`
- [ ] Proxy headers set correctly:
  - [ ] `X-Real-IP`
  - [ ] `X-Forwarded-For`
  - [ ] `X-Forwarded-Proto`
  - [ ] `X-Forwarded-Host`
- [ ] Request timeouts configured
- [ ] Rate limiting configured (at least basic limits)
- [ ] Gzip compression enabled

## HTTPS / TLS

- [ ] TLS certificate installed (Let's Encrypt / Certbot or commercial)
- [ ] Certificate auto-renewal configured and tested
- [ ] HTTP -> HTTPS redirect working
- [ ] Modern TLS configuration (TLS 1.2+, secure ciphers)
- [ ] HSTS header verified (should appear on HTTPS responses)
- [ ] `SESSION_COOKIE_SECURE = True` (cookies only over HTTPS)

## ProxyFix (If Behind Reverse Proxy)

- [ ] `ProxyFix` middleware added to app with correct trust levels
- [ ] `x_for=1` (trust 1 X-Forwarded-For)
- [ ] `x_proto=1` (trust 1 X-Forwarded-Proto)
- [ ] `x_host=1` (trust 1 X-Forwarded-Host)
- [ ] `url_for(..., _external=True)` generates correct HTTPS URLs

## Security Hardening

- [ ] `TRUSTED_HOSTS` configured with production domain(s)
- [ ] `SESSION_COOKIE_SECURE = True`
- [ ] `SESSION_COOKIE_HTTPONLY = True`
- [ ] `SESSION_COOKIE_SAMESITE = 'Lax'`
- [ ] All security headers verified in production response
- [ ] `MAX_CONTENT_LENGTH` set
- [ ] Database uses strong credentials (not defaults)

## Logging

- [ ] Log level set to `INFO` or `WARNING` (not `DEBUG`)
- [ ] Logs written to file or log aggregator
- [ ] Log rotation configured
- [ ] Sensitive data filter applied to log handlers
- [ ] Werkzeug access logs handled (disabled or routed to file)
- [ ] Application logs include request context

## Error Monitoring

- [ ] Sentry (or equivalent) configured with project DSN
- [ ] Error notifications tested (trigger a test error)
- [ ] 500 errors are reported to monitoring service
- [ ] Alert thresholds configured

## Process Management

- [ ] Process manager configured:
  - [ ] systemd unit (Linux) with `Restart=always`
  - [ ] or Supervisor config
  - [ ] or Docker container with restart policy
- [ ] Application starts automatically on system boot
- [ ] Graceful restart configured (e.g., `ExecReload=/bin/kill -HUP $MAINPID`)
- [ ] Maximum memory/CPU limits set (cgroups, Docker limits)

## Database

- [ ] Database created and accessible from production server
- [ ] Database user has minimal required permissions
- [ ] Database migrations applied successfully
- [ ] Database backups configured and tested
- [ ] Connection pooling configured (if applicable)

## Health Checks

- [ ] Health endpoint (`/health` or `/api/health`) returns 200
- [ ] Readiness endpoint checks critical dependencies (database, cache)
- [ ] Load balancer configured to use health checks
- [ ] Health check does NOT require authentication

## Static & Media Files

- [ ] Static files served by reverse proxy, not Flask
- [ ] Cache headers set for static files (`Cache-Control`, `Expires`)
- [ ] Uploaded files stored in persistent volume (not ephemeral container storage)
- [ ] Media files backed up (if critical)

## Performance

- [ ] Database queries optimized (no N+1 queries)
- [ ] Appropriate caching strategy (if needed)
- [ ] Static assets minified and compressed
- [ ] CDN considered for static assets (if applicable)

## Documentation

- [ ] Deployment procedure documented (even if just README)
- [ ] Rollback procedure documented and tested
- [ ] Environment variables documented in `.env.example`
- [ ] Monitoring/alerting contacts documented

## Post-Deployment Verification

- [ ] Application loads without errors
- [ ] Home page renders (if applicable)
- [ ] Health endpoint responds
- [ ] Key user flows tested (login, core features)
- [ ] SSL certificate valid (check in browser)
- [ ] Security headers present (check with `curl -I` or browser dev tools)
- [ ] Logs are being written
- [ ] Error monitoring receiving data
- [ ] Database migrations applied

## Backup & Recovery

- [ ] Database backup schedule configured
- [ ] Backup restoration procedure documented and tested
- [ ] Application code is in version control (can rebuild from repo)
- [ ] Instance/deployment config backed up separately
