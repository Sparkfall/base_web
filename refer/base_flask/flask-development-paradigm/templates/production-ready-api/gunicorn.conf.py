# templates/production-ready-api/gunicorn.conf.py
"""Gunicorn production configuration."""
import multiprocessing
import os

# ── Binding ────────────────────────────────────────────────
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"

# ── Workers ────────────────────────────────────────────────
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"       # sync, gevent, eventlet, gthread
threads = 1                 # threads per worker (for gthread)

# ── Timeouts ───────────────────────────────────────────────
timeout = 30                # worker timeout in seconds
graceful_timeout = 30       # graceful shutdown timeout
keepalive = 2               # keep-alive connections

# ── Logging ────────────────────────────────────────────────
accesslog = "-"             # "-" = stdout
errorlog = "-"              # "-" = stderr
loglevel = os.environ.get('LOG_LEVEL', 'info')
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# ── Application ────────────────────────────────────────────
wsgi_app = "wsgi:app"

# ── Process ────────────────────────────────────────────────
proc_name = "production-flask-api"
preload_app = True          # load app before forking workers
daemon = False              # run in foreground (for process manager)
