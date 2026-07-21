# Deployment Reference

> **Sources:** [Deploying to Production](https://flask.palletsprojects.com/en/stable/deploying/), [Gunicorn](https://flask.palletsprojects.com/en/stable/deploying/gunicorn/), [Waitress](https://flask.palletsprojects.com/en/stable/deploying/waitress/), [ProxyFix](https://flask.palletsprojects.com/en/stable/deploying/proxy_fix/)

## The Golden Rule

> **"Do not use the development server when deploying to production. It is intended for use only during local development. It is not designed to be particularly secure, stable, or efficient."**
> — [Flask Deploying to Production docs](https://flask.palletsprojects.com/en/stable/deploying/)

The built-in `flask run` server is single-threaded, single-process, and does not handle concurrent requests properly. It has no process management, no security hardening, and no performance optimization. It is a **development tool only.**

---

## WSGI Servers

### Gunicorn (Linux/macOS — Recommended)

Gunicorn is the most widely used WSGI server for Flask in production.

**Installation:**
```bash
pip install gunicorn
```

**Configuration (`gunicorn.conf.py`):**
```python
# gunicorn.conf.py
"""Gunicorn production configuration."""
import multiprocessing

# ── Binding ────────────────────────────────────────────────
bind = "0.0.0.0:8000"                     # Listen on all interfaces, port 8000

# ── Worker Processes ───────────────────────────────────────
workers = multiprocessing.cpu_count() * 2 + 1  # Recommended formula
worker_class = "sync"                      # sync (default), gevent, eventlet, gthread
threads = 1                                # Threads per worker (for gthread class)

# ── Timeouts ───────────────────────────────────────────────
timeout = 30                               # Worker timeout (seconds)
graceful_timeout = 30                      # Graceful shutdown timeout
keepalive = 2                              # Keep-alive connections

# ── Logging ────────────────────────────────────────────────
accesslog = "-"                            # "-" = stdout, or path to file
errorlog = "-"                             # "-" = stderr, or path to file
loglevel = "info"                          # debug, info, warning, error, critical
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# ── Application Loading ────────────────────────────────────
# Using application factory:
wsgi_app = "app:create_app()"

# ── Process Naming ─────────────────────────────────────────
proc_name = "my-flask-app"

# ── Server Mechanics ───────────────────────────────────────
preload_app = True                         # Load app before forking workers
daemon = False                             # Run in foreground (for process manager)
```

**Running Gunicorn:**
```bash
# Basic usage
gunicorn 'app:create_app()'

# With config file
gunicorn -c gunicorn.conf.py

# Override specific settings
gunicorn 'app:create_app()' --bind 0.0.0.0:8000 --workers 4 --timeout 30
```

**Worker Types:**
| Type | Use Case |
|------|----------|
| `sync` | Default. One request per worker. Good for CPU-bound or simple apps. |
| `gevent` | Async I/O. Good for I/O-bound, long-polling, many concurrent connections. |
| `eventlet` | Similar to gevent. Use if already using eventlet in your app. |
| `gthread` | Threads per worker. Good when you need shared memory within a worker. |

### Waitress (Windows / Cross-platform)

Waitress is a pure-Python WSGI server. It's the recommended choice on Windows where Gunicorn does not run.

**Installation:**
```bash
pip install waitress
```

**Running Waitress:**
```bash
waitress-serve --host 0.0.0.0 --port 8000 'app:create_app()'
```

Waitress does not have a config file format like Gunicorn. Configure via CLI arguments or programmatic use:

```python
# wsgi.py
from waitress import serve
from app import create_app

app = create_app()
serve(app, host='0.0.0.0', port=8000, threads=4)
```

### uWSGI

High-performance C-based WSGI server. Good for very high traffic. More complex configuration.

### ASGI (Quart, Hypercorn)

For async support (WebSockets, SSE, high concurrency), consider running Flask via ASGI:

```bash
pip install hypercorn
hypercorn 'app:create_app()' --bind 0.0.0.0:8000
```

Note: Flask itself is synchronous. For true async, consider [Quart](https://quart.palletsprojects.com/) (Flask-compatible async framework).

---

## Reverse Proxy

Always place a reverse proxy in front of your WSGI server in production. Benefits:

- TLS termination (HTTPS)
- Static file serving (much faster than Flask)
- Request buffering (slow client protection)
- Rate limiting
- Compression
- Load balancing across multiple workers

### Nginx Configuration (Recommended)

```nginx
# /etc/nginx/sites-available/myapp
upstream flask_app {
    server 127.0.0.1:8000;
    # Add more servers for load balancing:
    # server 127.0.0.1:8001;
}

server {
    listen 80;
    server_name example.com www.example.com;

    # Redirect HTTP to HTTPS
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name example.com www.example.com;

    # ── SSL Configuration (via Certbot / Let's Encrypt) ────
    ssl_certificate     /etc/letsencrypt/live/example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;

    # ── Security ────────────────────────────────────────────
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # ── Request Size Limit ──────────────────────────────────
    client_max_body_size 16M;

    # ── Timeouts ────────────────────────────────────────────
    proxy_read_timeout 30s;
    proxy_connect_timeout 5s;
    proxy_send_timeout 30s;

    # ── Static Files (served directly by Nginx) ─────────────
    location /static/ {
        alias /var/www/myapp/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # ── Uploaded Files ──────────────────────────────────────
    location /uploads/ {
        alias /var/www/myapp/uploads/;
    }

    # ── Proxy to Flask (Gunicorn) ───────────────────────────
    location / {
        proxy_pass http://flask_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-Prefix /;

        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

---

## ProxyFix Middleware

When behind a reverse proxy, Flask sees the proxy's IP and `http` scheme. `ProxyFix` corrects this using the `X-Forwarded-*` headers set by Nginx.

```python
# app/__init__.py
from werkzeug.middleware.proxy_fix import ProxyFix

def create_app():
    app = Flask(__name__)
    # ... other setup ...

    # Trust the first (and only) reverse proxy
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_for=1,      # Trust 1 X-Forwarded-For header
        x_proto=1,    # Trust 1 X-Forwarded-Proto header
        x_host=1,     # Trust 1 X-Forwarded-Host header
        x_prefix=1    # Trust 1 X-Forwarded-Prefix header
    )
    return app
```

**When to use:** Anytime Flask is behind Nginx, Apache, AWS ELB, Google Cloud Load Balancer, or similar.

**Why it matters:**
- `url_for(..., _external=True)` generates correct URLs (https:// not http://)
- `request.remote_addr` shows the real client IP, not the proxy's IP
- `request.host` and `request.scheme` reflect the external URL

---

## Production Deployment Checklist

- [ ] `DEBUG = False` (set via production config class, not runtime)
- [ ] `TESTING = False`
- [ ] `SECRET_KEY` set via environment variable (never in code or version control)
- [ ] `SECRET_KEY` value is a strong random key (`python -c 'import secrets; print(secrets.token_hex())'`)
- [ ] `SESSION_COOKIE_SECURE = True` (requires HTTPS)
- [ ] `SESSION_COOKIE_HTTPONLY = True`
- [ ] `SESSION_COOKIE_SAMESITE = 'Lax'`
- [ ] `SESSION_COOKIE_DOMAIN` is NOT set (or explicitly configured)
- [ ] `TRUSTED_HOSTS` configured with your domain(s)
- [ ] `MAX_CONTENT_LENGTH` set (e.g., 16 MB)
- [ ] Security headers on every response (CSP, HSTS, X-Content-Type-Options, X-Frame-Options, Referrer-Policy)
- [ ] `ProxyFix` middleware configured (if behind reverse proxy)
- [ ] WSGI server (Gunicorn/Waitress) used — NOT `flask run`
- [ ] Reverse proxy (Nginx/Apache) configured for static files, HTTPS, rate limiting
- [ ] HTTPS enforced (HTTP → HTTPS redirect at reverse proxy level)
- [ ] TLS certificate installed and auto-renewing (Certbot/Let's Encrypt)
- [ ] Health check endpoint responding (e.g., `/health`, `/health/ready`)
- [ ] Logging configured (to file or log aggregator, not just stdout)
- [ ] Error monitoring set up (Sentry or equivalent)
- [ ] Database migrations prepared and tested
- [ ] Process manager configured (systemd, supervisord)
- [ ] Environment variables documented and set on the server
- [ ] `.env.example` committed; real `.env` git-ignored
- [ ] `instance/` folder git-ignored
- [ ] Backup and restore procedures documented and tested
- [ ] Dependency versions pinned (`requirements.txt` or `pyproject.toml` with exact versions)

---

## Process Management

### systemd (Linux)

```ini
# /etc/systemd/system/myapp.service
[Unit]
Description=My Flask Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/myapp
Environment="FLASK_ENV=production"
EnvironmentFile=/var/www/myapp/.env
ExecStart=/var/www/myapp/.venv/bin/gunicorn -c gunicorn.conf.py
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now myapp
sudo systemctl status myapp
```

### Supervisor (Cross-platform)

```ini
# /etc/supervisor/conf.d/myapp.conf
[program:myapp]
command=/var/www/myapp/.venv/bin/gunicorn -c gunicorn.conf.py
directory=/var/www/myapp
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/myapp/gunicorn.log
environment=FLASK_ENV=production
```

---

## Hosting Platforms

| Platform | Notes |
|----------|-------|
| **PythonAnywhere** | Beginner-friendly; free tier available; Flask-specific docs |
| **Google Cloud Run** | Serverless containers; auto-scaling; pay-per-use |
| **AWS Elastic Beanstalk** | Managed platform; handles load balancing, scaling |
| **Azure App Service** | Managed; Linux/Windows; CI/CD integration |
| **Heroku alternatives** (Render, Fly.io, Railway) | Simple deployment; git-push workflow |

For most hosting platforms, you'll need to configure `ProxyFix` (they put a reverse proxy in front of your app).

---

## Static File Serving in Production

**Flask should NOT serve static files in production.** The reverse proxy handles it much faster.

However, if you need Flask to serve them (e.g., small internal tool), use `send_from_directory`:

```python
from flask import send_from_directory

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.static_folder, filename)
```

---

## Health Check Endpoint

Every production service needs health checks for monitoring and load balancers:

```python
# app/blueprints/health.py
from flask import Blueprint, jsonify
from app.extensions import db

health_bp = Blueprint('health', __name__, url_prefix='/health')

@health_bp.route('/')
def health():
    """Basic health check — is the process running?"""
    return jsonify(status='ok', service='my-app')

@health_bp.route('/ready')
def ready():
    """Readiness check — can this instance serve traffic?"""
    # Check critical dependencies
    try:
        db.session.execute('SELECT 1')
        return jsonify(status='ready', database='connected')
    except Exception as e:
        return jsonify(status='not_ready', error=str(e)), 503

@health_bp.route('/live')
def live():
    """Liveness check — is the application alive?"""
    return jsonify(status='alive')
```
