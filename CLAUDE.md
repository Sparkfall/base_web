# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Status

This is a newly initialized project with no code yet. The intended structure is a full-stack application:

```
dyproject/
├── backend/          # Backend application
├── frontend/         # Frontend application
├── refer/            # Development reference templates (SQL, Flask, Vue)
├── skills/           # Project-level Claude Code skills (manually configured during development)
├── workrecord/       # Auto-recorded work progress logs (via Stop hook)
├── .claude/          # Claude Code configuration (hooks, settings)
└── README.md
```

## Architecture (Planned)

- **Monorepo** with separate `frontend/` and `backend/` directories
- Git branch: `master` (primary development branch)
- No build system, framework, or dependencies have been set up yet

## Development Reference Templates (`refer/`)

The `refer/` directory contains development guidance templates. These are NOT skills — they are reference materials to consult when working on this project.

### `refer/base_sql/`

SQL development paradigm prompt — use as reference for writing, reviewing, and optimizing SQL. Covers: dialect detection, schema design, naming conventions, DDL/DML patterns, JOIN/CTE/window functions, transactions, indexing, query optimization, SQL injection prevention, migration patterns.

### `refer/base_flask/`

Flask development paradigm skill package — reference for Flask project structure, application factory pattern, blueprints, configuration management, security headers, error handling, testing with pytest, production deployment (Gunicorn/Waitress + Nginx).

### `refer/base_vue/`

Vue 3 + TypeScript development reference, including:

- `reference.md` — Vue ecosystem official documentation links
- `skills/vue-project-structure/` — Project directory structure and naming conventions
- `skills/vue-api-layer/` — Axios encapsulation, interceptors, API module organization
- `skills/vue-data-persistence/` — localStorage/sessionStorage, Pinia persistence, encryption
- `skills/vue-code-documentation/` — JSDoc conventions, component documentation

## Project Skills (`skills/`)

The `skills/` directory holds project-level Claude Code skills that are manually configured during development. Unlike `refer/` (which are reference templates), skills in this directory are meant to be loaded and triggered automatically. Add project-specific skills here as the codebase grows.

## Work Records (`workrecord/`)

Automatically populated by a Stop hook (`.claude/hooks/record-work.ps1`). Each session end generates a markdown file named `YYYY-MM-DD-NN.md` with a session summary template. Fill in the summary, changes, and next steps sections.

## Development Notes

- No build/lint/test commands exist yet — these should be documented here once the project is scaffolded
- No CI/CD pipeline is configured
- No environment variable files or configuration exist
