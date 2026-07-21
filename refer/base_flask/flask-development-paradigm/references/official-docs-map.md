# Official Documentation Map

This reference maps every Flask development concept to its authoritative source in the official Flask / Pallets documentation.

## Flask Documentation (3.1.x stable)

| Page | URL |
|------|-----|
| Tutorial (Overview) | https://flask.palletsprojects.com/en/stable/tutorial/ |
| Project Layout | https://flask.palletsprojects.com/en/stable/tutorial/layout/ |
| Application Setup (Factory) | https://flask.palletsprojects.com/en/stable/tutorial/factory/ |
| Define and Access the Database | https://flask.palletsprojects.com/en/stable/tutorial/database/ |
| Blueprints and Views | https://flask.palletsprojects.com/en/stable/tutorial/views/ |
| Templates | https://flask.palletsprojects.com/en/stable/tutorial/templates/ |
| Static Files | https://flask.palletsprojects.com/en/stable/tutorial/static/ |
| Blog Blueprint | https://flask.palletsprojects.com/en/stable/tutorial/blog/ |
| Make the Project Installable | https://flask.palletsprojects.com/en/stable/tutorial/install/ |
| Test Coverage | https://flask.palletsprojects.com/en/stable/tutorial/tests/ |
| Deploy to Production (Tutorial) | https://flask.palletsprojects.com/en/stable/tutorial/deploy/ |
| Modular Applications with Blueprints | https://flask.palletsprojects.com/en/stable/blueprints/ |
| Templates (Guide) | https://flask.palletsprojects.com/en/stable/templating/ |
| Testing Flask Applications | https://flask.palletsprojects.com/en/stable/testing/ |
| Handling Application Errors | https://flask.palletsprojects.com/en/stable/errorhandling/ |
| Debugging Application Errors | https://flask.palletsprojects.com/en/stable/debugging/ |
| Configuration Handling | https://flask.palletsprojects.com/en/stable/config/ |
| Logging | https://flask.palletsprojects.com/en/stable/logging/ |
| Security Considerations | https://flask.palletsprojects.com/en/stable/web-security/ |
| Deploying to Production | https://flask.palletsprojects.com/en/stable/deploying/ |
| The Application Context | https://flask.palletsprojects.com/en/stable/appcontext/ |
| The Request Context | https://flask.palletsprojects.com/en/stable/reqcontext/ |
| Application Structure and Lifecycle | https://flask.palletsprojects.com/en/stable/lifecycle/ |
| Signals | https://flask.palletsprojects.com/en/stable/signals/ |
| CLI | https://flask.palletsprojects.com/en/stable/cli/ |
| Extensions | https://flask.palletsprojects.com/en/stable/extensions/ |
| Flask Extension Development | https://flask.palletsprojects.com/en/stable/extensiondev/ |

### Patterns for Flask
| Pattern | URL |
|---------|-----|
| Large Applications as Packages | https://flask.palletsprojects.com/en/stable/patterns/packages/ |
| Application Factories | https://flask.palletsprojects.com/en/stable/patterns/appfactories/ |
| Application Dispatching | https://flask.palletsprojects.com/en/stable/patterns/appdispatch/ |
| Using URL Processors | https://flask.palletsprojects.com/en/stable/patterns/urlprocessors/ |
| SQLite 3 with Flask | https://flask.palletsprojects.com/en/stable/patterns/sqlite3/ |
| SQLAlchemy in Flask | https://flask.palletsprojects.com/en/stable/patterns/sqlalchemy/ |
| File Uploads | https://flask.palletsprojects.com/en/stable/patterns/fileuploads/ |
| Caching | https://flask.palletsprojects.com/en/stable/patterns/caching/ |
| View Decorators | https://flask.palletsprojects.com/en/stable/patterns/viewdecorators/ |
| Form Validation with WTForms | https://flask.palletsprojects.com/en/stable/patterns/wtforms/ |
| Template Inheritance | https://flask.palletsprojects.com/en/stable/patterns/templateinheritance/ |
| Message Flashing | https://flask.palletsprojects.com/en/stable/patterns/flashing/ |
| JavaScript, fetch, and JSON | https://flask.palletsprojects.com/en/stable/patterns/javascript/ |
| Lazily Loading Views | https://flask.palletsprojects.com/en/stable/patterns/lazyloading/ |
| Background Tasks with Celery | https://flask.palletsprojects.com/en/stable/patterns/celery/ |

### Deployment Guides
| Server | URL |
|--------|-----|
| Gunicorn | https://flask.palletsprojects.com/en/stable/deploying/gunicorn/ |
| Waitress | https://flask.palletsprojects.com/en/stable/deploying/waitress/ |
| mod_wsgi | https://flask.palletsprojects.com/en/stable/deploying/mod_wsgi/ |
| uWSGI | https://flask.palletsprojects.com/en/stable/deploying/uwsgi/ |
| gevent | https://flask.palletsprojects.com/en/stable/deploying/gevent/ |
| ASGI | https://flask.palletsprojects.com/en/stable/deploying/asgi/ |
| ProxyFix | https://flask.palletsprojects.com/en/stable/deploying/proxy_fix/ |

## Pallets Ecosystem

| Project | URL | Role in Flask |
|---------|-----|---------------|
| Werkzeug | https://werkzeug.palletsprojects.com/en/stable/ | WSGI toolkit, request/response, routing, test client |
| Jinja | https://jinja.palletsprojects.com/en/stable/ | Template engine, autoescape, filters |
| Click | https://click.palletsprojects.com/en/stable/ | CLI framework, commands, test runner |
| ItsDangerous | https://itsdangerous.palletsprojects.com/en/stable/ | Cryptographic signing, session security |

## Concept → Source Mapping

| Concept | Primary Source | Key Takeaway |
|---------|---------------|--------------|
| Application Factory | Tutorial: Application Setup, Patterns: App Factories | create_app() function; testing + multiple instance benefits |
| Blueprints | Modular Applications with Blueprints | Business-domain split; url_prefix; template_folder |
| Configuration | Configuration Handling | Class-based inheritance; instance folder; env vars |
| App Context | The Application Context | current_app, g proxies; no import-time app dependency |
| Request Context | The Request Context | request, session proxies; context lifecycle per worker |
| Testing | Testing Flask Applications | pytest fixtures; test client; app_context/test_request_context |
| Error Handling | Handling Application Errors | HTTPException; custom API exceptions; JSON error responses |
| Security | Security Considerations | Debug off; cookie security; CSP/HSTS; TRUSTED_HOSTS |
| Deployment | Deploying to Production | WSGI server required; reverse proxy; ProxyFix |
| Logging | Logging | dictConfig; app.logger; SMTP handler; request formatter |
| CLI | Command Line Interface | Click integration; custom commands; factory auto-detection |
| Extensions | Extensions, Extension Development | Module-level create; init_app() in factory |
| Templates | Templates, Jinja docs | Autoescape ON; quote attributes; avoid `|safe` with user data |
| JSON API | JavaScript/fetch/JSON, Error Handling | jsonify(); request.json; unified error format |
| Static Files | Static Files, Blueprint docs | Blueprint static_folder; reverse proxy in production |
| Signals | Signals | request_started/finished; got_request_exception; appcontext lifecycle |

## What Is NOT Authoritative

The following sources MUST NOT be used as the basis for mandatory Flask conventions:

- Personal blogs or tutorial websites (including popular ones like Real Python, DigitalOcean tutorials, etc.)
- Stack Overflow answers or forum discussions
- AI-generated content about Flask
- YouTube tutorials or video courses
- Books not published/maintained by the Pallets project
- Third-party extension documentation (unless the task specifically involves that extension)

Non-official sources may be consulted for context or alternative perspectives, but any rule labeled "must" or "required" in this skill must be traceable to Flask/Pallets official documentation or Anthropic's Claude Skills documentation.
