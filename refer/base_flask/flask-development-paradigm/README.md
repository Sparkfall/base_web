# Flask Development Paradigm — Skill 包生成记录

## 概述

本 Skill 包根据 `prompt.txt` 中的需求规格，基于 Flask / Pallets 官方文档系统调研生成。最终产物是一个可直接放入 Claude Skills 系统的技能包目录，包含 SKILL.md、参考文档、项目模板、检查清单和独立示例。

**生成时间:** 2026-06-12
**Flask 文档版本:** 3.1.x (stable)
**目标 Python:** 3.10+

---

## 调研过程

### 第一阶段：逐页阅读 Flask 官方文档

按照 `prompt.txt` 要求的资料清单，逐页抓取并解析了以下 Flask 3.1.x stable 文档页面：

| # | 页面 | URL | 关键收获 |
|---|------|-----|---------|
| 1 | Tutorial (Overview) | `/en/stable/tutorial/` | 整体教程结构、blog 应用蓝图 |
| 2 | Project Layout | `/en/stable/tutorial/layout/` | 单文件 vs package 决策、flaskr 目录结构、`.gitignore` |
| 3 | Application Setup | `/en/stable/tutorial/factory/` | `create_app()` 规范形式、`instance_relative_config`、test_config 参数 |
| 4 | Patterns for Flask | `/en/stable/patterns/` | 完整模式索引：factory、package、dispatch、sqlite3、file upload 等 |
| 5 | Application Factories | `/en/stable/patterns/appfactories/` | Factory 三步模式；Extensions 两阶段 init_app；factory improvements |
| 6 | Large Applications as Packages | `/en/stable/patterns/packages/` | Package 结构、Blueprint 结合使用 |
| 7 | Modular Applications with Blueprints | `/en/stable/blueprints/` | Blueprint 创建/注册/嵌套/资源/errorhandler/url_for |
| 8 | Configuration Handling | `/en/stable/config/` | 全部内置配置值、类继承模式、instance folder、环境变量加载 |
| 9 | Testing Flask Applications | `/en/stable/testing/` | pytest fixtures (app/client/runner)、session testing、CLI runner、context testing |
| 10 | Handling Application Errors | `/en/stable/errorhandling/` | HTTPException 层次、自定义业务异常、JSON API 错误格式、Sentry 集成 |
| 11 | Security Considerations | `/en/stable/web-security/` | XSS/CSRF/CSP/HSTS/clickjacking/JSON security/Set-Cookie/Host header |
| 12 | Deploying to Production | `/en/stable/deploying/` | WSGI 服务器角色、Gunicorn/Waitress/gevent/ASGI、反向代理 |
| 13 | The Application Context | `/en/stable/appcontext/` | `current_app`/`g` 代理、`app_context()`、teardown、lifetime |
| 14 | The Request Context | `/en/stable/reqcontext/` | `request`/`session` 代理、context lifecycle、preprocess_request、signals |
| 15 | Logging | `/en/stable/logging/` | `dictConfig`、SMTP handler、request formatter、Werkzeug 日志 |
| 16 | Patterns: SQLAlchemy | `/en/stable/patterns/sqlalchemy/` | Flask-SQLAlchemy 扩展模式 |
| 17 | Patterns: File Uploads | `/en/stable/patterns/fileuploads/` | `secure_filename`、上传安全 |
| 18 | Patterns: View Decorators | `/en/stable/patterns/viewdecorators/` | 装饰器模式 |
| 19 | Patterns: Template Inheritance | `/en/stable/patterns/templateinheritance/` | Jinja 模板继承 |
| 20 | Patterns: JavaScript/fetch/JSON | `/en/stable/patterns/javascript/` | `jsonify`、`request.json`、API 范式 |
| 21 | Patterns: Celery | `/en/stable/patterns/celery/` | 后台任务集成 |
| 22 | Signals | `/en/stable/signals/` | Flask 信号系统 |
| 23 | Application Structure & Lifecycle | `/en/stable/lifecycle/` | 应用生命周期 |
| 24 | CLI | `/en/stable/cli/` | Click 集成、自定义命令 |
| 25 | Extensions / Extension Dev | `/en/stable/extensions/` + `/extensiondev/` | 扩展开发规范 |

### 第二阶段：追溯 Pallets 生态文档

通过 Flask 文档中的交叉引用，间接获取了以下 Pallets 项目的关键概念：

| 项目 | 涉及概念 |
|------|---------|
| **Werkzeug** | `Request`/`Response` 对象、`HTTPException` 层次、`ProxyFix` 中间件、`test.Client`/`EnvironBuilder`、`LocalProxy`、routing |
| **Jinja** | autoescape（默认开启）、`|safe` 过滤器、模板继承、context processor、XSS 防护 |
| **Click** | `@app.cli.command()`、`click.option`、`FlaskCliRunner`、`Result.output` |
| **ItsDangerous** | `TimedSerializer`、session cookie 签名、`SECRET_KEY` 角色、密钥轮换 |

### 第三阶段：交叉验证与规则提取

1. 将每个 Flask 官方文档页面与其推荐的模式交叉比对
2. 识别出 10 条核心原则，每条可追溯到官方文档 URL
3. 提取了 4 种项目规模决策路径（minimal / medium / production / refactor）
4. 编制了 15 项反模式清单（禁止事项）
5. 从官方 Testing 页面提取了完整的 pytest fixture 模式
6. 从 Security 页面提取了安全响应头完整列表及推荐值
7. 从 Deploying 页面提取了 WSGI 服务器选择决策树

### 第四阶段：Skill 包组装

使用多代理并行工作流，分 4 个阶段生成所有文件：

```
Phase 1: SKILL.md (主技能文件)
Phase 2: references/ (6 个参考文档)
Phase 3: templates/ (3 套完整项目模板，共 36 个文件)
Phase 4: checklists/ (4 个检查清单) + examples/ (6 个独立代码示例)
```

---

## 核心结论

基于官方文档调研，以下是驱动整个 Skill 包的 10 条核心结论：

| # | 结论 | 官方来源 |
|---|------|---------|
| 1 | **Application Factory 是默认模式** — 全局 `app` 仅在 ≤3 路由的 demo 中可接受 | [Tutorial: Application Setup], [Patterns: App Factories] |
| 2 | **扩展两阶段初始化** — 模块级创建 `db = SQLAlchemy()`，工厂中 `db.init_app(app)` | [Factories & Extensions] |
| 3 | **Blueprint 按业务域组织** — 不是按技术层（views/models/controllers） | [Modular Applications with Blueprints] |
| 4 | **配置类继承** — `Config` → `DevelopmentConfig` / `TestingConfig` / `ProductionConfig` | [Configuration: Development/Production] |
| 5 | **永远不硬编码 SECRET_KEY** — 使用环境变量或 instance folder | [Builtin Configuration Values: SECRET_KEY] |
| 6 | **生产环境 DEBUG=False** — 使用 `--debug` CLI flag，不写在代码中 | [DEBUG config], [Security Considerations] |
| 7 | **安全响应头** — 每个响应必须设置 HSTS、CSP、X-Content-Type-Options、X-Frame-Options | [Security Headers] |
| 8 | **开发服务器不用于生产** — 使用 Gunicorn/Waitress + Nginx 反向代理 | [Deploying to Production] |
| 9 | **pytest + fixtures** — `app`/`client`/`runner` fixtures in `conftest.py` | [Testing Flask Applications] |
| 10 | **视图函数应薄** — 解析请求 → 调用 service → 格式化响应；业务逻辑在 services/ | [Tutorial] 中 blueprint 委托 db helper 的模式 |

---

## 包内容统计

```
总文件数:    53
总大小:      208.7 KB

SKILL.md:        1 文件  (408 行，含 YAML frontmatter)
references/:     6 文件  (official-docs-map, project-structure, factory-blueprint,
                          configuration-security, testing-error-handling, deployment)
templates/:     36 文件
  minimal-api:            2 文件
  factory-blueprint-app: 14 文件
  production-ready-api:  20 文件
checklists/:     4 文件  (new-project, code-review, security, deployment)
examples/:       6 文件  (app_factory, blueprint, config, test_client,
                          error_handler, security_headers)
```

---

## 规范来源边界

### ✅ 作为硬规范来源（必须遵守）

- [Flask Documentation 3.1.x (stable)](https://flask.palletsprojects.com/en/stable/)
- [Werkzeug Documentation](https://werkzeug.palletsprojects.com/en/stable/)
- [Jinja Documentation](https://jinja.palletsprojects.com/en/stable/)
- [Click Documentation](https://click.palletsprojects.com/en/stable/)
- [ItsDangerous Documentation](https://itsdangerous.palletsprojects.com/en/stable/)
- [Anthropic Claude Skills Documentation](https://docs.anthropic.com/)

### ❌ 明确不作为规范来源

- 个人博客或教程网站（包括 Real Python、DigitalOcean 等）
- Stack Overflow 答案或论坛讨论
- AI 生成的 Flask 内容
- YouTube 教程或视频课程
- 非 Pallets 项目维护的书籍
- 第三方扩展文档（除非任务明确涉及该扩展）

---

## 质量自检

| 检查项 | 状态 | 说明 |
|--------|------|------|
| 符合 Flask 官方模式 | ✅ | 所有模式可追溯到 flask.palletsprojects.com |
| 符合 Claude Skill 结构 | ✅ | SKILL.md + references + templates + checklists + examples |
| 覆盖安全 | ✅ | security-checklist.md + security_headers_example.py + SKILL.md §11 |
| 覆盖测试 | ✅ | testing-error-handling.md + test_client_example.py + 所有模板含 tests/ |
| 覆盖部署 | ✅ | deployment.md + deployment-checklist.md + gunicorn.conf.py |
| 无过度工程化 | ✅ | 提供 3 级模板 (minimal → medium → production)，按需选择 |
| 无不安全默认值 | ✅ | 所有 production config 强制 SESSION_COOKIE_SECURE=True, DEBUG=False |
| 非 FastAPI 风格 | ✅ | 纯 Flask/WSGI 范式，无 async/await 模式 |
| Python 3.10+ | ✅ | 使用 `str \| None` 等现代语法（仅类型提示），核心 API 兼容 |
| 非伪代码 | ✅ | 所有代码可运行（除明确标注 "uncomment when using a real DB" 的位置） |

---

## 调研原始数据

调研摘要见: [`research-summary.md`](../research-summary.md)
（位于项目根目录，记录了文档版本、已调研页面清单和核心结论）
