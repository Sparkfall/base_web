# Flask Development Paradigm Skill — 调研摘要

## 官方文档版本

- Flask 3.1.x (stable)
- Werkzeug 3.1.x
- Jinja (via Flask templating)
- Click 8.x (via Flask CLI)
- ItsDangerous (via Flask session)

## 已调研的官方资料清单

### Flask 官方文档 (flask.palletsprojects.com/en/stable/)

1. ✅ Tutorial — Project Layout, Application Setup (factory), Blueprints, Tests, Deploy
2. ✅ Patterns for Flask — Application Factories, Large Applications as Packages
3. ✅ Modular Applications with Blueprints — full blueprint docs
4. ✅ Configuration Handling — all config values, best practices, instance folders
5. ✅ Testing Flask Applications — fixtures, test client, CLI runner, contexts
6. ✅ Handling Application Errors — error handlers, JSON API errors, custom exceptions
7. ✅ Security Considerations — XSS, CSRF, Security Headers, Host validation
8. ✅ Deploying to Production — WSGI servers, reverse proxy, hosting platforms
9. ✅ The Application Context — current_app, g, app_context()
10. ✅ The Request Context — request, session, context lifecycle
11. ✅ Logging — basic config, email errors, request info injection

### Pallets 相关官方文档 (通过 Flask 文档间接引用)

- Werkzeug: request/response, WSGI, routing, test client, HTTPException
- Jinja: autoescape, templates, filters, context processors
- Click: CLI commands, test runner
- ItsDangerous: session signing, SECRET_KEY

## 核心结论

1. **Application Factory 是必须优先使用的模式** — Flask 官方 Tutorial 和 Patterns 都明确推荐
2. **扩展必须在模块级创建、在工厂中 init_app** — 避免导入时绑定具体 app
3. **Blueprint 按业务模块拆分** — 不是按技术层拆分
4. **配置必须分层: Base/Development/Testing/Production** — 使用类继承
5. **永远不要在生产中开启 debug mode** — 使用 `--debug` flag 而非代码硬编码
6. **安全响应头是必须的** — SESSION_COOKIE_SECURE, HTTPONLY, SAMESITE, CSP, HSTS
7. **开发服务器不能用于生产** — 必须使用 Gunicorn/Waitress + Nginx reverse proxy
8. **pytest + fixtures 是官方测试标准** — app/client/runner fixtures
9. **JSON API 必须统一错误响应格式** — 使用自定义异常类 + errorhandler
10. **不硬编码 SECRET_KEY** — 使用环境变量或 instance folder

## 调研方法

- 直接读取 Flask 官方 stable 文档 11+ 页面
- 交叉验证 Pallets 项目文档
- 所有规则可追溯到官方文档原文
- 未使用任何博客、教程或论坛作为规范来源
