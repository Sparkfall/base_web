# SQL Development Paradigm Skill

## 1. Purpose

This skill defines **engineering-grade SQL development paradigms** for AI coding assistants. It is not a tutorial. It is a set of mandatory rules, conventions, guardrails, and self-check processes that the AI must follow when:

- Writing SQL queries, DDL, or DML
- Reviewing SQL written by humans or other AI
- Refactoring legacy SQL
- Designing database schemas
- Creating migration scripts
- Optimizing query performance
- Handling transactions and concurrency
- Integrating SQL with application code

The skill is **dialect-aware**: it enforces correct syntax and features for PostgreSQL, MySQL, SQLite, SQL Server, and Oracle, and defaults to standard SQL when the dialect is unknown.

**Reference sources (official documentation only):**

| Source                                 | Primary URL                                                                              |
| -------------------------------------- | ---------------------------------------------------------------------------------------- |
| PostgreSQL 18                          | https://www.postgresql.org/docs/current/                                                 |
| MySQL 8.4 Reference Manual             | https://dev.mysql.com/doc/refman/8.4/en/                                                 |
| SQLite                                 | https://www.sqlite.org/docs.html                                                         |
| SQL Server Transact-SQL                | https://learn.microsoft.com/en-us/sql/t-sql/                                             |
| Oracle Database SQL Language Reference | https://docs.oracle.com/en/database/oracle/oracle-database/23/sqlrf/                     |
| OWASP SQL Injection Prevention         | https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html |
| OWASP Query Parameterization           | https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html   |
| ISO/IEC 9075:2023                      | SQL Standard (referenced via official implementations)                                   |

---

## 2. When to Use This Skill

Invoke this skill whenever the AI is asked to:

- Write any SQL statement (SELECT, INSERT, UPDATE, DELETE, MERGE, UPSERT, DDL, DCL)
- Design or modify a database schema
- Create or review migration scripts
- Optimize a slow query
- Design indexes
- Handle database transactions
- Integrate SQL with application code (Python, Node.js, Java, Go, etc.)
- Review SQL for security vulnerabilities
- Refactor or modernize legacy SQL
- Explain or document database objects
- Compare SQL across database dialects

---

## 3. When Not to Use This Skill

Do NOT invoke this skill for:

- General database administration (backup, restore, user management) — unless SQL is involved
- NoSQL database queries (MongoDB, Redis, Cassandra, etc.)
- ORM configuration that does not involve raw SQL
- Database installation or server configuration
- Pure data analysis questions that don't involve writing SQL
- Discussions about database theory without code generation

---

## 4. Required Inputs Before Writing SQL

Before generating any SQL, the AI must attempt to determine or explicitly ask for:

1. **Target database dialect** (PostgreSQL / MySQL / SQLite / SQL Server / Oracle / Standard SQL)
2. **Target database version** (features vary by version; e.g., MySQL 5.7 lacks CTEs and window functions)
3. **Table schema** — columns, types, constraints, indexes (if unavailable, state assumptions)
4. **Data volume** — approximate row counts (impacts index decisions, JOIN strategy, pagination)
5. **Query purpose** — what problem does this SQL solve?
6. **Expected call frequency** — ad-hoc, batch, or high-frequency OLTP (impacts performance budget)
7. **Concurrency profile** — read-heavy, write-heavy, mixed (impacts isolation level and index trade-offs)
8. **Existing indexes** — avoid redundant indexes
9. **Application language/driver** — for correct parameterization syntax

If any of these are unknown and the task depends on them, the AI must **explicitly state its assumptions** before generating SQL.

---

## 5. SQL Dialect Detection

### 5.1 Dialect Identification

When a project or codebase is provided, detect the dialect by:

| Signal                                           | Likely Dialect                 |
| ------------------------------------------------ | ------------------------------ |
| `psycopg2`, `asyncpg`, `node-postgres`           | PostgreSQL                     |
| `mysql-connector`, `pymysql`, `mysql2`, `mysqli` | MySQL / MariaDB                |
| `sqlite3` (Python), `better-sqlite3` (Node)      | SQLite                         |
| `mssql`, `tedious`, `pyodbc` + SQL Server driver | SQL Server                     |
| `cx_Oracle`, `oracledb`, `node-oracledb`         | Oracle                         |
| `typeorm`, `prisma`, `knex`, `drizzle`           | Check `DATABASE_URL` or config |
| `.sql` files in migrations folder                | Check surrounding config       |
| Docker Compose `image: postgres` / `mysql`       | The corresponding database     |

### 5.2 Dialect Feature Table

| Feature                       | PostgreSQL                                                                      | MySQL 8.4                                                          | SQLite 3.45+                                                    | SQL Server 2022                                                    | Oracle 23ai                               |
| ----------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------------------- | ------------------------------------------------------------------ | ----------------------------------------- |
| Auto-increment PK             | `GENERATED AS IDENTITY` / `SERIAL`                                              | `AUTO_INCREMENT`                                                   | `INTEGER PRIMARY KEY`                                           | `IDENTITY(1,1)`                                                    | `GENERATED AS IDENTITY`                   |
| UPSERT                        | `INSERT ... ON CONFLICT DO UPDATE`                                              | `INSERT ... ON DUPLICATE KEY UPDATE` / `REPLACE`                   | `INSERT ... ON CONFLICT DO UPDATE` / `REPLACE`                  | `MERGE`                                                            | `MERGE`                                   |
| RETURNING                     | `RETURNING` clause                                                              | Not supported                                                      | `RETURNING` (3.35.0+)                                           | `OUTPUT` clause                                                    | `RETURNING ... INTO`                      |
| LIMIT / OFFSET                | `LIMIT n OFFSET m`                                                              | `LIMIT n OFFSET m`                                                 | `LIMIT n OFFSET m`                                              | `OFFSET m ROWS FETCH NEXT n ROWS ONLY`                             | `OFFSET m ROWS FETCH NEXT n ROWS ONLY`    |
| JSON type                     | `json`, `jsonb`                                                                 | `JSON`                                                             | JSON functions (no native type)                                 | Use `OPENJSON` / `FOR JSON`                                        | `JSON`                                    |
| Boolean type                  | `boolean`                                                                       | `BOOL` / `BOOLEAN` (alias for TINYINT)                             | No native bool (INTEGER 0/1)                                    | `bit`                                                              | No native bool (NUMBER(1))                |
| CHECK constraint              | Full enforcement                                                                | Enforced (8.0.16+)                                                 | Enforced (can be disabled via PRAGMA)                           | Full enforcement                                                   | Full enforcement                          |
| Partial/filtered index        | `CREATE INDEX ... WHERE`                                                        | Not supported                                                      | `CREATE INDEX ... WHERE`                                        | `CREATE INDEX ... WHERE`                                           | Not supported (function-based workaround) |
| Covering index (INCLUDE)      | `INCLUDE (col)` (11+)                                                           | Not needed (clustered PK)                                          | Not supported (all indexes covering)                            | `INCLUDE (col)`                                                    | Not supported                             |
| CTE (WITH)                    | `WITH` / `WITH RECURSIVE`                                                       | `WITH` / `WITH RECURSIVE` (8.0+)                                   | `WITH` / `WITH RECURSIVE`                                       | `WITH` / `WITH cte AS (...)`                                       | `WITH` (subquery factoring)               |
| Window functions              | Full support                                                                    | Full support (8.0+)                                                | Full support (3.25.0+)                                          | Full support                                                       | Full support                              |
| Full-text search              | `tsvector` / `tsquery`                                                          | `FULLTEXT` index + `MATCH ... AGAINST`                             | `FTS5` extension                                                | Full-Text Search                                                   | Oracle Text                               |
| Arrays                        | Native `integer[]`, `text[]`                                                    | JSON arrays only                                                   | Not supported                                                   | Not supported                                                      | VARRAY / nested tables                    |
| ENUM                          | Native `CREATE TYPE ... AS ENUM`                                                | Native `ENUM('a','b')`                                             | Not supported (CHECK workaround)                                | Not supported (CHECK workaround)                                   | Not supported (CHECK workaround)          |
| Transaction isolation         | Read Uncommitted / Read Committed / Repeatable Read / Serializable (impl. as 3) | Read Uncommitted / Read Committed / Repeatable Read / Serializable | Serializable (WAL mode); Read Uncommitted (DELETE from non-WAL) | Read Uncommitted / Read Committed / Repeatable Read / Serializable | Read Committed / Serializable / Read Only |
| Default isolation             | **Read Committed**                                                              | **Repeatable Read**                                                | **Serializable** (WAL mode)                                     | **Read Committed**                                                 | **Read Committed**                        |
| Materialized views            | `CREATE MATERIALIZED VIEW`                                                      | Not supported                                                      | Not supported (can simulate)                                    | `CREATE MATERIALIZED VIEW`                                         | `CREATE MATERIALIZED VIEW`                |
| ILIKE (case-insensitive LIKE) | `ILIKE`                                                                         | Not supported (use `LOWER()`)                                      | `LIKE` is case-insensitive for ASCII                            | Not supported (use `LOWER()`)                                      | Not supported (use `UPPER()`)             |
| String concatenation          | `\|\|`                                                                          | `CONCAT()`                                                         | `\|\|`                                                          | `+`                                                                | `\|\|`                                    |
| Comment syntax                | `--` and `/* */`                                                                | `--` and `/* */` and `#`                                           | `--` and `/* */`                                                | `--` and `/* */`                                                   | `--` and `/* */`                          |

> **Important**: When a feature's availability depends on a specific version, the AI must note that version requirement. For example: "MySQL CTEs require MySQL 8.0+."

### 5.3 When Dialect Is Unknown

If the target database dialect cannot be determined:

1. Generate **standard SQL** (ISO/IEC 9075) where possible
2. Add a prominent note: *"Generated as standard SQL. This may require adaptation for your specific database. Please confirm your database dialect and version."*
3. Avoid dialect-specific features (RETURNING, AUTO_INCREMENT, IDENTITY, LIMIT without OFFSET, proprietary UPSERT)
4. Use `-- dialect: unknown` comment at the top of each SQL block

---

## 6. Core Engineering Principles

These are **mandatory constraints**, not suggestions. Every SQL generated must comply unless an exception is explicitly noted with justification.

### 6.1 Dialect First

Always confirm and state the target database dialect before writing SQL. Never mix dialect features without explanation.

### 6.2 Schema First

Understand the table structure, constraints, and relationships before writing business queries. If schema is unknown, state assumptions.

### 6.3 Constraints Over Application Code

Enforce data integrity at the database level (PRIMARY KEY, FOREIGN KEY, UNIQUE, NOT NULL, CHECK, DEFAULT). Don't rely solely on application logic.

### 6.4 Parameterized Queries Mandatory

Never concatenate user input into SQL strings. Always use parameterized queries / prepared statements with the correct placeholder syntax for the application driver.

### 6.5 No Unbounded Queries

Every SELECT must have a reasonable LIMIT (or equivalent) unless it's a documented data export, migration, or admin operation. Default limit: 1000 rows for interactive queries.

### 6.6 Explicit Columns Over SELECT *

Always list columns explicitly. The only acceptable `SELECT *` use cases:

- Ad-hoc exploration in a SQL client
- `EXISTS (SELECT 1 FROM ...)` where column selection is irrelevant
- `INSERT INTO ... SELECT * FROM ...` in ETL scripts with compatible tables
- Database tooling/inspection queries

### 6.7 Explicit Transaction Boundaries

Multi-statement operations that modify data must use explicit `BEGIN` / `COMMIT` / `ROLLBACK`. State the rollback strategy for failure cases.

### 6.8 Index Design Follows Query Patterns

Every index must be justified by one or more specific query patterns (WHERE, JOIN, ORDER BY, GROUP BY, DISTINCT). Never create indexes "just in case."

### 6.9 EXPLAIN-Driven Optimization

Performance claims must be verifiable. When optimizing, show the EXPLAIN plan, identify the bottleneck, then propose the change.

### 6.10 Migration Must Be Reversible

Every schema change must include an up migration, a down migration, and an assessment of locking/performance impact on large tables.

---

## 7. Schema Design Paradigm

### 7.1 Table Design Principles

1. **Every table must have a primary key.**
   
   - Prefer single-column integer/serial keys for OLTP
   - Use natural keys only when the key is small, stable, and universally unique
   - UUIDs are acceptable for distributed systems but be aware of fragmentation in B-tree indexes; consider `uuid` v7 (time-ordered) in PostgreSQL

2. **Normalize to 3NF by default, denormalize with documented justification.**
   
   - 3NF eliminates update anomalies
   - Denormalize only for: read-performance on high-traffic paths, aggregation pre-computation, or reporting tables

3. **Use appropriate data types:**
   
   - Monetary values: `numeric(19,4)` or `DECIMAL(19,4)` — never `float`/`real`/`double`
   - Timestamps: `timestamptz` (PostgreSQL), `DATETIME` (MySQL), `DATETIMEOFFSET` (SQL Server), `TIMESTAMP WITH TIME ZONE` (Oracle) — prefer UTC storage
   - Variable-length text: `text` / `VARCHAR` (not `CHAR(n)` unless fixed-length by domain)
   - Booleans: native `boolean` where available; `TINYINT(1)` / `INTEGER` with CHECK otherwise
   - Identifiers/codes: choose length-appropriate VARCHAR; don't default to VARCHAR(255)

4. **Add standard audit columns to every business table:**
   
   ```sql
   created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
   updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
   -- Optionally:
   created_by  UUID REFERENCES users(id),
   updated_by  UUID REFERENCES users(id)
   ```

5. **For soft-delete patterns:**
   
   ```sql
   deleted_at  TIMESTAMPTZ,  -- NULL = not deleted
   ```
   
   Add partial indexes that exclude deleted rows when most queries filter on `deleted_at IS NULL`:
   
   ```sql
   CREATE UNIQUE INDEX idx_active_code ON products(code) WHERE deleted_at IS NULL;
   ```

6. **For multi-tenancy:**
   
   ```sql
   tenant_id  UUID NOT NULL REFERENCES tenants(id),
   ```
   
   All queries must include `WHERE tenant_id = ?`. Consider Row-Level Security (PostgreSQL) for enforcement.

### 7.2 Naming Conventions

| Object                 | Convention                                         | Example                                              |
| ---------------------- | -------------------------------------------------- | ---------------------------------------------------- |
| Table                  | `snake_case`, plural (or singular — be consistent) | `users`, `order_items`, `product_categories`         |
| Column                 | `snake_case`, singular                             | `user_id`, `created_at`, `order_status`              |
| Primary Key            | `id` (single-column) or `{table}_id`               | `id` or `user_id`                                    |
| Foreign Key            | `{referenced_table}_id`                            | `user_id`, `order_id`, `parent_category_id`          |
| Index                  | `idx_{table}_{column(s)}`                          | `idx_users_email`, `idx_orders_user_created`         |
| Unique Constraint      | `uq_{table}_{column(s)}`                           | `uq_users_email`, `uq_order_items_order_product`     |
| Check Constraint       | `ck_{table}_{rule}`                                | `ck_orders_amount_positive`, `ck_users_age_range`    |
| Foreign Key Constraint | `fk_{table}_{referenced_table}`                    | `fk_orders_users`, `fk_order_items_orders`           |
| Sequence               | `{table}_{column}_seq`                             | `users_id_seq`, `orders_order_number_seq`            |
| Trigger                | `trg_{table}_{when}_{event}`                       | `trg_orders_before_insert`, `trg_users_after_update` |
| View                   | `v_{name}`                                         | `v_active_users`, `v_order_summary`                  |
| Materialized View      | `mv_{name}`                                        | `mv_daily_sales`                                     |
| Function               | `fn_{action}_{description}`                        | `fn_get_user_orders`, `fn_calculate_tax`             |
| Enum Type              | `{name}_t`                                         | `order_status_t`, `user_role_t`                      |

**Rules:**

- Use `snake_case` consistently. Never use CamelCase, PascalCase, or kebab-case.
- Names must be meaningful — avoid `a`, `b`, `t1`, `col1`, `data`, `temp`.
- Abbreviate sparingly: `qty` is acceptable; `q` is not. `desc` is ambiguous (description or descending?). Use `description` or `sort_desc`.
- Boolean columns: `is_active`, `is_deleted`, `has_subscription` — prefix with `is_`, `has_`, `can_`, `should_`.
- Date/time columns: `{event}_at` for timestamps (`created_at`, `updated_at`, `deleted_at`, `shipped_at`).
- Avoid reserved words as identifiers. Check dialect-specific reserved word lists.

### 7.3 Schema Design Examples

#### PostgreSQL Schema: Users, Orders, Order Items, Products

```sql
-- ============================================================
-- PostgreSQL: E-commerce Core Schema
-- ============================================================

-- Enum types
CREATE TYPE order_status_t AS ENUM (
    'pending', 'confirmed', 'processing', 'shipped',
    'delivered', 'cancelled', 'refunded'
);

CREATE TYPE payment_status_t AS ENUM (
    'pending', 'authorized', 'captured', 'failed', 'refunded'
);

-- Users table
CREATE TABLE users (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email           VARCHAR(255) NOT NULL,
    password_hash   TEXT NOT NULL,
    full_name       VARCHAR(200) NOT NULL,
    phone           VARCHAR(50),
    is_active       BOOLEAN NOT NULL DEFAULT true,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX idx_users_email ON users(email) WHERE is_active = true;

-- Products table
CREATE TABLE products (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku             VARCHAR(50) NOT NULL,
    name            VARCHAR(500) NOT NULL,
    description     TEXT,
    unit_price      NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    currency        CHAR(3) NOT NULL DEFAULT 'CNY',
    is_active       BOOLEAN NOT NULL DEFAULT true,
    stock_quantity  INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    category_id     BIGINT NOT NULL REFERENCES product_categories(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_category ON products(category_id) WHERE is_active = true;
CREATE INDEX idx_products_name_trgm ON products USING GIN (name gin_trgm_ops); -- for fuzzy search

-- Orders table
CREATE TABLE orders (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_number    VARCHAR(32) NOT NULL,
    user_id         BIGINT NOT NULL REFERENCES users(id),
    status          order_status_t NOT NULL DEFAULT 'pending',
    payment_status  payment_status_t NOT NULL DEFAULT 'pending',
    subtotal        NUMERIC(12,2) NOT NULL CHECK (subtotal >= 0),
    tax_amount      NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (tax_amount >= 0),
    shipping_amount NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (shipping_amount >= 0),
    total_amount    NUMERIC(12,2) NOT NULL CHECK (total_amount >= 0),
    currency        CHAR(3) NOT NULL DEFAULT 'CNY',
    shipping_address JSONB,
    notes           TEXT,
    ordered_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX idx_orders_number ON orders(order_number);
CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status) WHERE status NOT IN ('delivered', 'cancelled');
CREATE INDEX idx_orders_created_at ON orders(created_at DESC);

-- Order items table
CREATE TABLE order_items (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id        BIGINT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id      BIGINT NOT NULL REFERENCES products(id),
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(12,2) NOT NULL CHECK (unit_price >= 0),
    total_price     NUMERIC(12,2) NOT NULL CHECK (total_price >= 0),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE UNIQUE INDEX uq_order_items_order_product ON order_items(order_id, product_id);
```

#### MySQL 8.4 Version (Key Differences Highlighted)

```sql
-- ============================================================
-- MySQL 8.4: E-commerce Core Schema
-- Differences from PostgreSQL version marked with ***
-- ============================================================

CREATE TABLE users (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY,  -- *** MySQL uses AUTO_INCREMENT
    email           VARCHAR(255) NOT NULL,
    password_hash   TEXT NOT NULL,
    full_name       VARCHAR(200) NOT NULL,
    phone           VARCHAR(50),
    is_active       TINYINT(1) NOT NULL DEFAULT 1,       -- *** No native BOOLEAN, use TINYINT(1)
    created_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),  -- *** DATETIME, not TIMESTAMPTZ
    updated_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    UNIQUE KEY uq_users_email (email)                    -- *** UK via KEY syntax
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE products (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY,
    sku             VARCHAR(50) NOT NULL,
    name            VARCHAR(500) NOT NULL,
    description     TEXT,
    unit_price      DECIMAL(12,2) NOT NULL,              -- *** DECIMAL, not NUMERIC
    currency        CHAR(3) NOT NULL DEFAULT 'CNY',
    is_active       TINYINT(1) NOT NULL DEFAULT 1,
    stock_quantity  INT NOT NULL DEFAULT 0,
    category_id     BIGINT NOT NULL,
    created_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    UNIQUE KEY uq_products_sku (sku),
    INDEX idx_products_category (category_id),           -- *** No partial indexes in MySQL
    CONSTRAINT ck_products_price CHECK (unit_price >= 0), -- *** CHECK enforced 8.0.16+
    CONSTRAINT ck_products_stock CHECK (stock_quantity >= 0),
    CONSTRAINT fk_products_category FOREIGN KEY (category_id) REFERENCES product_categories(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE orders (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_number    VARCHAR(32) NOT NULL,
    user_id         BIGINT NOT NULL,
    status          ENUM('pending','confirmed','processing','shipped','delivered','cancelled','refunded') NOT NULL DEFAULT 'pending',
    payment_status  ENUM('pending','authorized','captured','failed','refunded') NOT NULL DEFAULT 'pending',
    subtotal        DECIMAL(12,2) NOT NULL,
    tax_amount      DECIMAL(12,2) NOT NULL DEFAULT 0,
    shipping_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
    total_amount    DECIMAL(12,2) NOT NULL,
    currency        CHAR(3) NOT NULL DEFAULT 'CNY',
    shipping_address JSON,                                -- *** MySQL natively handles JSON
    notes           TEXT,
    ordered_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    updated_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
    UNIQUE KEY uq_orders_number (order_number),
    INDEX idx_orders_user (user_id),
    INDEX idx_orders_status (status),
    INDEX idx_orders_created (created_at),
    INDEX idx_orders_active_status (status, created_at),  -- *** Cover common WHERE combo instead of partial index
    CONSTRAINT ck_orders_amounts CHECK (subtotal >= 0 AND tax_amount >= 0 AND shipping_amount >= 0 AND total_amount >= 0),
    CONSTRAINT fk_orders_user FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE order_items (
    id              BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id        BIGINT NOT NULL,
    product_id      BIGINT NOT NULL,
    quantity        INT NOT NULL,
    unit_price      DECIMAL(12,2) NOT NULL,
    total_price     DECIMAL(12,2) NOT NULL,
    created_at      DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    CONSTRAINT ck_item_qty CHECK (quantity > 0),
    CONSTRAINT ck_item_price CHECK (unit_price >= 0 AND total_price >= 0),
    CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    CONSTRAINT fk_items_product FOREIGN KEY (product_id) REFERENCES products(id),
    UNIQUE KEY uq_order_items_order_product (order_id, product_id),
    INDEX idx_order_items_order (order_id),
    INDEX idx_order_items_product (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

#### SQLite Version (Key Differences Highlighted)

```sql
-- ============================================================
-- SQLite: E-commerce Core Schema
-- Differences from PostgreSQL version marked with ***
-- ============================================================

-- *** SQLite has no ENUM type; use TEXT with CHECK
-- *** SQLite uses dynamic typing; add STRICT mode for type safety

CREATE TABLE users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,     -- *** INTEGER PK = alias for rowid
    email           TEXT NOT NULL,
    password_hash   TEXT NOT NULL,
    full_name       TEXT NOT NULL,
    phone           TEXT,
    is_active       INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),  -- *** Boolean as INTEGER
    created_at      TEXT NOT NULL DEFAULT (datetime('now')), -- *** TEXT ISO-8601 timestamps
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
) STRICT;  -- *** STRICT mode for type enforcement (3.37.0+)

CREATE UNIQUE INDEX idx_users_email ON users(email) WHERE is_active = 1;  -- *** Partial indexes supported

CREATE TABLE products (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    sku             TEXT NOT NULL,
    name            TEXT NOT NULL,
    description     TEXT,
    unit_price      REAL NOT NULL CHECK (unit_price >= 0),  -- *** REAL for decimal (no NUMERIC strict enforcement)
    currency        TEXT NOT NULL DEFAULT 'CNY',
    is_active       INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    stock_quantity  INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    category_id     INTEGER NOT NULL REFERENCES product_categories(id),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
) STRICT;

CREATE UNIQUE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_category ON products(category_id) WHERE is_active = 1;
-- *** Foreign keys must be enabled per connection: PRAGMA foreign_keys = ON;

CREATE TABLE orders (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    order_number    TEXT NOT NULL,
    user_id         INTEGER NOT NULL REFERENCES users(id),
    status          TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending','confirmed','processing','shipped','delivered','cancelled','refunded')),
    payment_status  TEXT NOT NULL DEFAULT 'pending'
                    CHECK (payment_status IN ('pending','authorized','captured','failed','refunded')),
    subtotal        REAL NOT NULL CHECK (subtotal >= 0),
    tax_amount      REAL NOT NULL DEFAULT 0 CHECK (tax_amount >= 0),
    shipping_amount REAL NOT NULL DEFAULT 0 CHECK (shipping_amount >= 0),
    total_amount    REAL NOT NULL CHECK (total_amount >= 0),
    currency        TEXT NOT NULL DEFAULT 'CNY',
    shipping_address TEXT,                                  -- *** SQLite stores JSON as TEXT
    notes           TEXT,
    ordered_at      TEXT NOT NULL DEFAULT (datetime('now')),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
) STRICT;

CREATE UNIQUE INDEX idx_orders_number ON orders(order_number);
CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_orders_active_status ON orders(status) WHERE status NOT IN ('delivered', 'cancelled');
CREATE INDEX idx_orders_created ON orders(created_at DESC);

CREATE TABLE order_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id      INTEGER NOT NULL REFERENCES products(id),
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      REAL NOT NULL CHECK (unit_price >= 0),
    total_price     REAL NOT NULL CHECK (total_price >= 0),
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(order_id, product_id)
) STRICT;

CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
```

---

## 8. DDL Paradigm

### 8.1 CREATE TABLE Rules

1. **Always specify a PRIMARY KEY.** No exceptions for production tables.
2. **Specify NOT NULL explicitly** — don't rely on defaults. It documents intent.
3. **Name all constraints** — unnamed constraints produce cryptic auto-generated names, making migrations and error messages harder to debug.
4. **Use IF NOT EXISTS** in migration scripts that may be re-run.
5. **Specify ENGINE and CHARSET** for MySQL:
   
   ```sql
   ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
   ```
6. **Add comments to non-obvious columns and tables:**
   
   ```sql
   COMMENT ON TABLE orders IS 'Customer orders. One order = one checkout session.';
   COMMENT ON COLUMN orders.status IS 'Current order lifecycle state. See order_status_t for valid values.';
   ```
   
   MySQL: `COMMENT '...'` inline in column definition.
   SQL Server: `EXEC sp_addextendedproperty 'MS_Description', '...', 'SCHEMA', 'dbo', 'TABLE', 'orders';`

### 8.2 ALTER TABLE Rules

1. **Always include a down migration** for every ALTER.
2. **Assess locking impact** before recommending ALTER TABLE:
   - PostgreSQL: Adding a nullable column is instant; adding a NOT NULL column with default requires a full table rewrite (batch it). In PG 11+, adding a column with a non-volatile DEFAULT is instant.
   - MySQL: `ALGORITHM=INPLACE, LOCK=NONE` where possible; InnoDB online DDL has specific limitations.
   - SQLite: ALTER TABLE is limited. Renaming/adding columns works (3.25.0+). Dropping columns works (3.35.0+). Use the 12-step safe migration pattern for complex changes.
   - SQL Server: Use `WITH (ONLINE = ON)` for enterprise edition.
3. **Large table changes** (>10M rows): recommend batched migration with `CHECKPOINT` between batches, or use tools like `pt-online-schema-change` (MySQL) or `pg_repack` (PostgreSQL).

### 8.3 DROP TABLE Rules

1. **Always add a safety comment** for destructive operations:
   
   ```sql
   -- SAFETY: This drops the table and all its data. Verify no dependencies exist.
   -- Backed up as users_backup_20240612 before execution.
   DROP TABLE IF EXISTS users CASCADE;
   ```
2. **Use CASCADE with caution** in PostgreSQL — it drops dependent objects silently.
3. **Rename-before-drop strategy** for production: rename the old table, wait one release cycle, then drop it.

---

## 9. DML Paradigm

### 9.1 INSERT Rules

1. **Always specify the column list:**
   
   ```sql
   -- Good
   INSERT INTO users (email, full_name, is_active)
   VALUES ('alice@example.com', 'Alice Wang', true);
   
   -- Bad
   INSERT INTO users VALUES ('alice@example.com', 'Alice Wang', true);
   ```
   
   Rationale: Column-list INSERT survives column additions/reorderings and documents intent.

2. **Use RETURNING (or equivalent) to get generated values** instead of a follow-up SELECT:
   
   ```sql
   -- PostgreSQL / SQLite
   INSERT INTO orders (user_id, total_amount)
   VALUES (42, 99.99)
   RETURNING id, created_at;
   
   -- SQL Server
   INSERT INTO orders (user_id, total_amount)
   OUTPUT INSERTED.id, INSERTED.created_at
   VALUES (42, 99.99);
   
   -- MySQL (no RETURNING — use LAST_INSERT_ID() or a separate SELECT)
   INSERT INTO orders (user_id, total_amount) VALUES (42, 99.99);
   SELECT LAST_INSERT_ID();
   ```

3. **Batch INSERT with row limits** to avoid long locks and huge transactions:
   
   ```sql
   -- Insert in batches of 1000
   INSERT INTO audit_log (user_id, action, created_at)
   SELECT user_id, action, created_at
   FROM staging_audit_log
   ORDER BY id
   LIMIT 1000;
   ```

### 9.2 UPDATE Rules

1. **Always include a WHERE clause unless you intend to update every row.**
   
   ```sql
   -- Good
   UPDATE products SET is_active = false WHERE id = 12345;
   
   -- Dangerous — updates ALL rows
   UPDATE products SET is_active = false;
   -- If this is intentional, add a comment explaining why:
   -- Bulk deactivation: all products disabled for maintenance window
   UPDATE products SET is_active = false;
   ```

2. **Use optimistic locking for concurrent updates** where conflicts are possible:
   
   ```sql
   -- Check the version/timestamp before updating
   UPDATE products
   SET stock_quantity = stock_quantity - 1,
       updated_at = now(),
       version = version + 1
   WHERE id = 123
     AND version = 5
     AND stock_quantity > 0;
   
   -- Check rows affected: 0 means conflict (retry or error)
   ```

3. **Use RETURNING to avoid a separate SELECT:**
   
   ```sql
   UPDATE products
   SET stock_quantity = stock_quantity - :qty
   WHERE id = :product_id AND stock_quantity >= :qty
   RETURNING id, stock_quantity, updated_at;
   ```

### 9.3 DELETE Rules

1. **Prefer soft-delete for business data** (set `deleted_at = now()`) unless:
   
   - Data retention policy mandates physical deletion
   - GDPR/data subject access request requires erasure
   - The table is a staging/temporary table

2. **For hard-delete, always include WHERE:**
   
   ```sql
   -- Good
   DELETE FROM sessions WHERE expires_at < now() - INTERVAL '30 days';
   ```

3. **Use RETURNING to log what was deleted:**
   
   ```sql
   DELETE FROM sessions
   WHERE expires_at < now() - INTERVAL '30 days'
   RETURNING id, user_id, created_at;
   ```

### 9.4 UPSERT Rules

| Dialect         | Syntax                                                                                                |
| --------------- | ----------------------------------------------------------------------------------------------------- |
| PostgreSQL 9.5+ | `INSERT INTO ... ON CONFLICT (key) DO UPDATE SET ...`                                                 |
| SQLite 3.24+    | `INSERT INTO ... ON CONFLICT (key) DO UPDATE SET ...`                                                 |
| MySQL           | `INSERT INTO ... ON DUPLICATE KEY UPDATE col = VALUES(col)`                                           |
| SQL Server      | `MERGE INTO target USING source ON ... WHEN MATCHED THEN UPDATE ... WHEN NOT MATCHED THEN INSERT ...` |
| Oracle          | `MERGE INTO target USING source ON ... WHEN MATCHED THEN UPDATE ... WHEN NOT MATCHED THEN INSERT ...` |

**PostgreSQL / SQLite UPSERT:**

```sql
INSERT INTO user_preferences (user_id, theme, language)
VALUES (:user_id, :theme, :language)
ON CONFLICT (user_id) DO UPDATE SET
    theme = EXCLUDED.theme,
    language = EXCLUDED.language,
    updated_at = now();
```

**MySQL UPSERT:**

```sql
INSERT INTO user_preferences (user_id, theme, language)
VALUES (:user_id, :theme, :language)
ON DUPLICATE KEY UPDATE
    theme = VALUES(theme),
    language = VALUES(language),
    updated_at = NOW();
```

**SQL Server / Oracle MERGE:**

```sql
MERGE INTO user_preferences AS target
USING (SELECT :user_id AS user_id, :theme AS theme, :language AS language) AS source
ON target.user_id = source.user_id
WHEN MATCHED THEN
    UPDATE SET theme = source.theme, language = source.language, updated_at = GETDATE()
WHEN NOT MATCHED THEN
    INSERT (user_id, theme, language) VALUES (source.user_id, source.theme, source.language);
```

> **MERGE Caveat**: SQL Server's MERGE has known concurrency bugs in older versions. Consider using `IF EXISTS ... UPDATE ... ELSE ... INSERT` with explicit locking for high-concurrency scenarios. Verify behavior on your SQL Server version.

---

## 10. Query Writing Paradigm

### 10.1 SELECT Statement Structure

Format SELECT statements for readability:

```sql
SELECT
    u.id,
    u.email,
    u.full_name,
    COUNT(o.id) AS order_count,
    COALESCE(SUM(o.total_amount), 0) AS total_spent
FROM users AS u
LEFT JOIN orders AS o ON o.user_id = u.id AND o.status != 'cancelled'
WHERE u.is_active = true
  AND u.created_at >= :since_date
GROUP BY u.id, u.email, u.full_name
HAVING COUNT(o.id) > 0
ORDER BY total_spent DESC, u.id ASC
LIMIT :limit OFFSET :offset;
```

Rules:

- One clause per line for multi-clause queries
- Commas at the start of the line for columns (easier to comment out)
- Use meaningful table aliases (`users AS u`, not `users AS t1`)
- Always use `AS` for column aliases (explicit is better than implicit)
- Align conditions logically with indentation

### 10.2 WHERE Clause Best Practices

1. **Sargable conditions first** — conditions that can use indexes:
   
   ```sql
   -- Good: sargable (index-friendly)
   WHERE created_at >= '2024-01-01'
     AND status = 'active'
     AND user_id = 42
   
   -- Bad: non-sargable
   WHERE DATE(created_at) = '2024-01-01'    -- function prevents index use
     AND UPPER(email) = 'ALICE@EXAMPLE.COM' -- function prevents index use
     AND amount * 1.1 > 100                 -- expression prevents index use
   ```

2. **Rewrite non-sargable conditions:**
   
   ```sql
   -- Instead of: WHERE DATE(created_at) = '2024-01-01'
   -- Use:
   WHERE created_at >= '2024-01-01' AND created_at < '2024-01-02'
   
   -- Instead of: WHERE UPPER(email) = 'ALICE@EXAMPLE.COM'
   -- Use a case-insensitive collation, a generated column, or:
   WHERE email = LOWER(:input)  -- normalize input instead
   ```

3. **NULL semantics:**
   
   ```sql
   -- NULL is not equal to anything, not even NULL
   -- Use IS NULL / IS NOT NULL, never = NULL / != NULL
   
   -- Good
   WHERE deleted_at IS NULL
   WHERE deleted_at IS NOT NULL
   
   -- Bad
   WHERE deleted_at = NULL    -- always returns no rows
   WHERE deleted_at != NULL   -- always returns no rows
   ```

### 10.3 ORDER BY Rules

1. **Always specify ORDER BY when order matters.** Without ORDER BY, row order is undefined and may change between executions.
2. **For pagination, include a tie-breaker column** to ensure stable ordering:
   
   ```sql
   -- Unstable: rows with same created_at may shift between pages
   ORDER BY created_at DESC
   -- Stable: tie-breaker ensures deterministic order
   ORDER BY created_at DESC, id ASC
   ```
3. **Use column positions sparingly** — only in ad-hoc queries. In production code, use column names:
   
   ```sql
   -- Acceptable for ad-hoc
   ORDER BY 3 DESC, 1 ASC
   -- Required for production code
   ORDER BY total_spent DESC, id ASC
   ```

### 10.4 LIMIT / OFFSET Rules

1. **Always use LIMIT for production queries** unless full result set is explicitly required and justified.

2. **Keyset pagination (cursor-based) is preferred over OFFSET** for large tables:
   
   ```sql
   -- OFFSET pagination (becomes slow at high offsets)
   SELECT id, name FROM products
   ORDER BY id ASC
   LIMIT 20 OFFSET 100000;
   
   -- Keyset pagination (stable performance regardless of offset)
   SELECT id, name FROM products
   WHERE id > :last_seen_id
   ORDER BY id ASC
   LIMIT 20;
   ```

3. **For total count + pagination:**
   
   ```sql
   -- Run count separately (may use different indexes)
   SELECT COUNT(*) FROM products WHERE category_id = :cat_id AND is_active = true;
   
   -- Then fetch the page
   SELECT id, name, unit_price FROM products
   WHERE category_id = :cat_id AND is_active = true
   ORDER BY id ASC
   LIMIT :limit OFFSET :offset;
   ```

---

## 11. JOIN / CTE / Subquery / Window Function Paradigm

### 11.1 JOIN Rules

1. **Always use explicit JOIN syntax** (never implicit comma joins):
   
   ```sql
   -- Good
   SELECT u.name, o.order_number
   FROM users AS u
   INNER JOIN orders AS o ON o.user_id = u.id;
   
   -- Bad
   SELECT u.name, o.order_number
   FROM users AS u, orders AS o
   WHERE o.user_id = u.id;
   ```

2. **Use the right JOIN type:**
   
   - `INNER JOIN` — when matching rows must exist in both tables
   - `LEFT JOIN` — when you want all rows from the left table, with matching right-table data if present
   - `RIGHT JOIN` — rarely needed; rewrite as LEFT JOIN for readability
   - `CROSS JOIN` — explicit cartesian product; add a comment explaining why
   - `FULL OUTER JOIN` — when you need unmatched rows from both sides

3. **Filter LEFT JOIN correctly** — put conditions on the right table in the ON clause, not WHERE:
   
   ```sql
   -- Correct: includes users with no orders
   SELECT u.name, COUNT(o.id) AS order_count
   FROM users AS u
   LEFT JOIN orders AS o ON o.user_id = u.id AND o.status = 'confirmed'
   GROUP BY u.name;
   
   -- Wrong: WHERE filters out users with no orders (turns LEFT into INNER)
   SELECT u.name, COUNT(o.id) AS order_count
   FROM users AS u
   LEFT JOIN orders AS o ON o.user_id = u.id
   WHERE o.status = 'confirmed'  -- This nullifies the LEFT JOIN
   GROUP BY u.name;
   ```

4. **Anti-join (find rows that DON'T match):**
   
   ```sql
   -- Pattern 1: LEFT JOIN + IS NULL (widely compatible)
   SELECT u.*
   FROM users AS u
   LEFT JOIN orders AS o ON o.user_id = u.id
   WHERE o.id IS NULL;
   
   -- Pattern 2: NOT EXISTS (often most efficient)
   SELECT u.*
   FROM users AS u
   WHERE NOT EXISTS (
       SELECT 1 FROM orders AS o
       WHERE o.user_id = u.id
   );
   ```

5. **Avoid JOIN explosion** — aggregate before joining when possible:
   
   ```sql
   -- Good: aggregate first, then JOIN
   SELECT u.name, o_stats.order_count, o_stats.total_spent
   FROM users AS u
   LEFT JOIN (
       SELECT user_id, COUNT(*) AS order_count, SUM(total_amount) AS total_spent
       FROM orders
       GROUP BY user_id
   ) AS o_stats ON o_stats.user_id = u.id;
   
   -- Better than: JOIN then aggregate (risk of duplicate-counting across multiple JOINs)
   ```

### 11.2 CTE (Common Table Expression) Rules

1. **Use CTEs for readability** when a query has multiple logical steps:
   
   ```sql
   WITH active_users AS (
       SELECT id, email, full_name
       FROM users
       WHERE is_active = true AND deleted_at IS NULL
   ),
   user_order_stats AS (
       SELECT
           user_id,
           COUNT(*) AS order_count,
           SUM(total_amount) AS total_spent
       FROM orders
       WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
       GROUP BY user_id
   )
   SELECT
       u.email,
       u.full_name,
       COALESCE(s.order_count, 0) AS order_count,
       COALESCE(s.total_spent, 0) AS total_spent
   FROM active_users AS u
   LEFT JOIN user_order_stats AS s ON s.user_id = u.id
   ORDER BY s.total_spent DESC NULLS LAST
   LIMIT 100;
   ```

2. **CTE vs Subquery:**
   
   - CTE: when the same subquery is used multiple times, or for multi-step transformations
   - Subquery: for simple, single-use derived tables
   - In PostgreSQL, CTEs act as optimization fences (pre-12). In PG 12+, use `MATERIALIZED` / `NOT MATERIALIZED` to control:
     
     ```sql
     WITH cte AS NOT MATERIALIZED (SELECT ...)  -- inline like a subquery
     WITH cte AS MATERIALIZED (SELECT ...)      -- compute once, use multiple times
     ```

3. **Recursive CTEs** for hierarchical data:
   
   ```sql
   -- All subcategories under a given category (supported by PG, MySQL 8+, SQLite, SQL Server, Oracle)
   WITH RECURSIVE category_tree AS (
       -- Anchor: starting category
       SELECT id, name, parent_id, 0 AS depth
       FROM categories
       WHERE id = :root_category_id
   
       UNION ALL
   
       -- Recursive: children
       SELECT c.id, c.name, c.parent_id, ct.depth + 1
       FROM categories AS c
       INNER JOIN category_tree AS ct ON c.parent_id = ct.id
   )
   SELECT * FROM category_tree ORDER BY depth, name;
   ```

### 11.3 Window Function Rules

1. **Window functions are preferred over self-joins and correlated subqueries** for running totals, rankings, and comparisons across rows.

2. **Use ROW_NUMBER() for deduplication:**
   
   ```sql
   -- Keep the latest record per user_id
   WITH ranked AS (
       SELECT
           *,
           ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC) AS rn
       FROM user_activity_log
   )
   SELECT * FROM ranked WHERE rn = 1;
   ```

3. **Use LAG/LEAD for sequential comparison:**
   
   ```sql
   -- Find gaps in sequential IDs or compare consecutive rows
   SELECT
       id,
       amount,
       LAG(amount) OVER (ORDER BY id) AS prev_amount,
       amount - LAG(amount) OVER (ORDER BY id) AS delta
   FROM transactions
   WHERE account_id = :account_id
   ORDER BY id;
   ```

4. **Use SUM OVER for running totals:**
   
   ```sql
   SELECT
       date,
       daily_revenue,
       SUM(daily_revenue) OVER (ORDER BY date ROWS UNBOUNDED PRECEDING) AS cumulative_revenue
   FROM daily_sales
   ORDER BY date;
   ```

5. **Group Top-N (e.g., top 3 orders per user):**
   
   ```sql
   WITH ranked_orders AS (
       SELECT
           user_id,
           order_number,
           total_amount,
           ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY total_amount DESC) AS rank
       FROM orders
   )
   SELECT user_id, order_number, total_amount
   FROM ranked_orders
   WHERE rank <= 3;
   ```

6. **Window frames** — specify explicitly, don't rely on defaults:
   
   ```sql
   -- Default frame (RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
   SUM(amount) OVER (ORDER BY date)
   
   -- Explicit moving average over 7 rows
   AVG(amount) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
   ```

### 11.4 Subquery Rules

1. **Prefer EXISTS over IN for subqueries with large result sets:**
   
   ```sql
   -- EXISTS: stops at first match (efficient)
   SELECT * FROM users AS u
   WHERE EXISTS (SELECT 1 FROM orders AS o WHERE o.user_id = u.id);
   
   -- IN: materializes full subquery result first (may be slower for large sets)
   SELECT * FROM users
   WHERE id IN (SELECT user_id FROM orders);
   ```

2. **Correlated subqueries** are acceptable when the outer query limits how many times they run:
   
   ```sql
   -- OK: runs once per output row (limited by LIMIT)
   SELECT
       u.name,
       (SELECT COUNT(*) FROM orders AS o WHERE o.user_id = u.id) AS order_count
   FROM users AS u
   LIMIT 20;
   
   -- Use LEFT JOIN + GROUP BY instead for large result sets
   ```

3. **Never use subqueries that return more than one row where a scalar is expected.** Use `IN`, `ANY`, `ALL`, or `EXISTS`:
   
   ```sql
   -- Will error if subquery returns >1 row:
   WHERE id = (SELECT ...)  -- Bad unless guaranteed single row
   
   -- Safe:
   WHERE id IN (SELECT ...)
   ```

---

## 12. Transaction Paradigm

### 12.1 When to Use Explicit Transactions

Use explicit transactions for:

1. **Multi-table writes** that must be atomically consistent (e.g., order creation: insert order + insert order items + update inventory)
2. **Balance transfers** (debit one account, credit another)
3. **Inventory management** (decrement stock)
4. **Status transitions** that involve multiple rows
5. **Batch operations** where partial completion is unacceptable

### 12.2 Transaction Template

```sql
-- PostgreSQL / MySQL / SQLite
BEGIN;

-- Step 1: Lock or check preconditions
SELECT stock_quantity
FROM products
WHERE id = :product_id
FOR UPDATE;  -- Lock the row for update (PostgreSQL/MySQL)

-- Step 2: Perform operations
UPDATE products
SET stock_quantity = stock_quantity - :qty
WHERE id = :product_id AND stock_quantity >= :qty;

INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price)
VALUES (:order_id, :product_id, :qty, :unit_price, :qty * :unit_price);

-- Step 3: Verify invariants
-- (Handled by constraints; application can add assertions)

COMMIT;
-- On error: ROLLBACK;
```

### 12.3 Isolation Level Selection

| Scenario                          | Recommended Level                          | Rationale                            |
| --------------------------------- | ------------------------------------------ | ------------------------------------ |
| Simple CRUD, no contention        | Read Committed (default for most DBs)      | Adequate for most apps               |
| Financial transactions            | Repeatable Read or Serializable            | Prevent phantom/non-repeatable reads |
| Reporting / analytics (read-only) | Repeatable Read or use a replica           | Consistent snapshot of data          |
| Inventory with high contention    | Serializable or Repeatable Read with retry | Prevent overselling                  |
| User preferences / profiles       | Read Committed                             | Last-write-wins is acceptable        |

### 12.4 Transaction Isolation Level Syntax

```sql
-- PostgreSQL
BEGIN ISOLATION LEVEL SERIALIZABLE;
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;

-- MySQL
SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;
START TRANSACTION;

-- SQL Server
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
BEGIN TRANSACTION;

-- Oracle (only Read Committed and Serializable)
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;

-- SQLite
PRAGMA journal_mode=WAL;
BEGIN IMMEDIATE;  -- Acquire write lock early to avoid busy errors
```

### 12.5 Concurrency Conflict Handling

1. **Always retry transient failures:**
   
   ```python
   # Pseudocode for retry with exponential backoff
   max_retries = 3
   for attempt in range(max_retries):
       try:
           with connection:
               with connection.cursor() as cursor:
                   cursor.execute("BEGIN;")
                   # ... operations ...
                   cursor.execute("COMMIT;")
           break
       except SerializationFailure:
           if attempt == max_retries - 1:
               raise
           time.sleep(2 ** attempt * 0.1)
   ```

2. **PostgreSQL serialization failure**: SQLSTATE `40001` — always retry.

3. **MySQL deadlock**: Error 1213 — always retry.

4. **SQLite busy**: `SQLITE_BUSY` — retry with `busy_timeout` set.

5. **Optimistic locking**: check `rows_affected` after UPDATE; if 0, the row was modified by another transaction.

### 12.6 Transfer Transaction Example

```sql
-- PostgreSQL: Account-to-account transfer
DO $$
DECLARE
    v_from_balance numeric;
BEGIN
    -- Lock both rows to prevent deadlocks (always lock in consistent order: lower ID first)
    SELECT balance INTO v_from_balance
    FROM accounts
    WHERE id = LEAST(:from_id, :to_id)
    FOR UPDATE;

    SELECT balance INTO v_from_balance
    FROM accounts
    WHERE id = GREATEST(:from_id, :to_id)
    FOR UPDATE;

    -- Verify sufficient balance
    IF (SELECT balance FROM accounts WHERE id = :from_id) < :amount THEN
        RAISE EXCEPTION 'Insufficient balance';
    END IF;

    -- Transfer
    UPDATE accounts SET balance = balance - :amount WHERE id = :from_id;
    UPDATE accounts SET balance = balance + :amount WHERE id = :to_id;

    -- Audit log
    INSERT INTO transfer_log (from_id, to_id, amount, created_at)
    VALUES (:from_id, :to_id, :amount, now());
END $$;
```

---

## 13. Constraints and Data Integrity

### 13.1 Constraint Hierarchy (by priority)

1. **PRIMARY KEY** — every table must have one
2. **FOREIGN KEY** — all relationships must be declared (unless performance-critical path and explicitly justified)
3. **NOT NULL** — on all columns that are semantically required
4. **UNIQUE** — on all natural keys (email, username, sku, order_number)
5. **CHECK** — for domain constraints (positive amounts, valid enum values, reasonable ranges)
6. **DEFAULT** — for sensible default values

### 13.2 Foreign Key Strategy

1. **Always declare foreign keys** except when:
   
   - The referencing table is a massive append-only event/audit table (>100M rows) and FK validation on insert is measured and proven expensive
   - The referenced table is in a different database/microservice (logical FK, enforced in application layer)

2. **Choose ON DELETE action deliberately:**
   
   | Action                   | Use Case                                                                  |
   | ------------------------ | ------------------------------------------------------------------------- |
   | `CASCADE`                | Child rows have no meaning without parent (order_items → orders)          |
   | `SET NULL`               | Parent is optional after creation (user's default_address_id → addresses) |
   | `RESTRICT` / `NO ACTION` | Prevent accidental deletion (products referenced by active orders)        |
   | `SET DEFAULT`            | Rare; fallback to a known default record                                  |

3. **Index all foreign key columns.** The referencing side always needs an index for:
   
   - JOIN performance
   - ON DELETE/UPDATE CASCADE performance
   - Referential integrity checks on parent UPDATE/DELETE

### 13.3 Check Constraint Patterns

```sql
-- Range check
CHECK (unit_price >= 0)
CHECK (quantity > 0 AND quantity <= 999)

-- Enum simulation (when native ENUM unavailable)
CHECK (status IN ('pending', 'active', 'completed', 'cancelled'))

-- Mutual exclusion
CHECK (
    (email IS NOT NULL AND phone IS NULL) OR
    (email IS NULL AND phone IS NOT NULL) OR
    (email IS NOT NULL AND phone IS NOT NULL)
)

-- Date ordering
CHECK (start_date <= end_date)
CHECK (created_at <= updated_at)
```

### 13.4 Constraint Notes by Dialect

- **SQLite**: Foreign keys are NOT enforced by default. Must `PRAGMA foreign_keys = ON;` for each connection.
- **SQLite**: CHECK constraints can be disabled: `PRAGMA ignore_check_constraints = ON;`
- **MySQL**: CHECK constraints are enforced starting from 8.0.16. In earlier versions, they parse but don't enforce.
- **PostgreSQL**: CHECK constraints on domains are a powerful pattern for reusable validation.
- **SQL Server**: Use `WITH NOCHECK` to add a constraint without validating existing data (use with caution for legacy data).

---

## 14. Index Design Paradigm

### 14.1 When to Create an Index

Create an index when ALL of these are true:

1. The query is run frequently or is performance-critical
2. The index key columns match WHERE / JOIN / ORDER BY / GROUP BY / DISTINCT clauses
3. The expected selectivity is high (index filters to <5-10% of the table for B-tree)
4. The write overhead on INSERT/UPDATE/DELETE is acceptable

### 14.2 Index Types by Use Case

| Use Case                          | PostgreSQL                                        | MySQL                                | SQLite                                              | SQL Server                      |
| --------------------------------- | ------------------------------------------------- | ------------------------------------ | --------------------------------------------------- | ------------------------------- |
| Equality + range on single column | B-tree                                            | B-tree                               | B-tree                                              | B-tree (CLUSTERED/NONCLUSTERED) |
| Multi-column equality             | Composite B-tree (col order matters)              | Composite B-tree                     | Composite B-tree                                    | Composite                       |
| Full-text search                  | GIN (`gin_trgm_ops` for LIKE, `tsvector` for FTS) | FULLTEXT                             | FTS5 extension                                      | Full-Text Index                 |
| JSON queries                      | GIN on `jsonb`                                    | Multi-valued / functional            | Expression index on `json_extract()`                | Computed column + index         |
| Geospatial                        | GiST (PostGIS)                                    | SPATIAL (R-tree)                     | R-tree via extension                                | Spatial Index                   |
| Low-cardinality columns           | Partial index or BRIN (for time-series)           | Composite after high-selectivity col | Partial index                                       | Filtered index                  |
| Covering multiple columns         | Composite + `INCLUDE` for payload                 | Composite (InnoDB PK is clustered)   | Covering index (all indexes are covering in SQLite) | Composite + `INCLUDE`           |
| Unique constraint enforcement     | UNIQUE index                                      | UNIQUE index                         | UNIQUE index                                        | UNIQUE INDEX                    |
| Large time-series tables          | BRIN                                              | Partitioning                         | —                                                   | Columnstore                     |

### 14.3 Composite Index Column Order

The column order in a composite index matters critically:

```sql
-- For: WHERE user_id = ? AND status = ? ORDER BY created_at DESC
CREATE INDEX idx_orders_user_status_created ON orders(user_id, status, created_at DESC);
-- Column order: equality first (user_id), then equality (status), then ORDER BY (created_at)

-- For: WHERE category_id = ? AND created_at > ? ORDER BY price ASC
CREATE INDEX idx_products_cat_created_price ON products(category_id, created_at, price);
-- category_id: equality, created_at: range, price: sort — but range breaks sort column usage
-- Better: CREATE INDEX idx_products_cat_price_created ON products(category_id, price, created_at);
-- Then the planner can use index for sort if needed
```

**Column order rule of thumb:**

1. Equality conditions first (`=`, `IN`)
2. Range conditions (`>`, `<`, `BETWEEN`, `LIKE 'prefix%'`)
3. Sort columns (`ORDER BY`)
4. Covering columns (in `INCLUDE` clause, not in the key)

### 14.4 Index Patterns by Query Type

```sql
-- 1. Simple equality lookup
CREATE INDEX idx_users_email ON users(email);
-- Query: SELECT * FROM users WHERE email = ?;

-- 2. Composite equality
CREATE INDEX idx_orders_user_status ON orders(user_id, status);
-- Query: SELECT * FROM orders WHERE user_id = ? AND status = ?;

-- 3. Range scan + sort
CREATE INDEX idx_posts_user_created ON posts(user_id, created_at DESC);
-- Query: SELECT * FROM posts WHERE user_id = ? ORDER BY created_at DESC LIMIT 20;

-- 4. Covering index (avoid table access)
CREATE INDEX idx_users_email_name ON users(email) INCLUDE (full_name);
-- PostgreSQL/SQL Server: avoids heap lookup
-- Query: SELECT email, full_name FROM users WHERE email = ?;

-- 5. Partial index (filtered)
CREATE INDEX idx_active_users_email ON users(email) WHERE is_active = true;
-- Query: SELECT * FROM users WHERE is_active = true AND email = ?;
-- Much smaller index — only active users

-- 6. Expression/functional index
CREATE INDEX idx_users_lower_email ON users((LOWER(email)));
-- Query: SELECT * FROM users WHERE LOWER(email) = LOWER(?);

-- 7. Unique partial index (allow one active row per user)
CREATE UNIQUE INDEX uq_user_active_subscription ON subscriptions(user_id) WHERE status = 'active';
-- Prevents a user from having two active subscriptions

-- 8. Foreign key index (always needed!)
CREATE INDEX idx_order_items_order ON order_items(order_id);
-- Without this, ON DELETE CASCADE on orders scans order_items sequentially

-- 9. Full-text search index
-- PostgreSQL:
CREATE INDEX idx_products_name_trgm ON products USING GIN (name gin_trgm_ops);
-- MySQL:
ALTER TABLE products ADD FULLTEXT INDEX ftx_products_name (name);
-- SQLite:
CREATE VIRTUAL TABLE products_fts USING fts5(name, description);

-- 10. JSON index
-- PostgreSQL:
CREATE INDEX idx_orders_shipping_city ON orders USING GIN ((shipping_address -> 'city'));
-- MySQL 8.0.17+:
ALTER TABLE orders ADD INDEX idx_orders_shipping_city ((CAST(shipping_address->>'$.city' AS CHAR(100) ARRAY)));
```

### 14.5 Index Cost-Based Decisions

For each proposed index, state:

- **What it speeds up**: (the exact query pattern)
- **What it costs**: (INSERT/UPDATE/DELETE slowdown; storage space)
- **Alternatives considered**: (composite vs multiple single-column; partial vs full)

```markdown
Proposed: CREATE INDEX idx_orders_user_created ON orders(user_id, created_at DESC);

**Benefit**: Speeds up "user's recent orders" query:
  SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC LIMIT 20;
  Expected: sequential scan on ~5M-row table → index scan with LIMIT (sub-ms vs ~50ms)

**Cost**: ~200MB for 5M rows. Adds ~0.5ms per INSERT (one B-tree insert).
Orders receive ~100 INSERTs/min → ~50ms additional write time per minute.

**Alternatives**: Without composite, using single-col idx_orders_user_id: query still
needs to sort by created_at (filesort). The composite index eliminates the sort.

**Verdict**: Recommended. Write overhead is negligible relative to read benefit on a
read-heavy query that runs ~500x/minute on the user dashboard.
```

### 14.6 EXPLAIN Verification Template

```sql
-- Before optimization
EXPLAIN ANALYZE
SELECT * FROM orders WHERE user_id = 42 ORDER BY created_at DESC LIMIT 20;

-- Expected output (PostgreSQL):
-- Limit (cost=0.00..X rows=20) (actual time=...)
--   -> Index Scan Backward using idx_orders_user_created on orders
--      (cost=0.00..X rows=20) (actual time=...)

-- After: show that the index is used and performance improved
```

---

## 15. Query Performance Paradigm

### 15.1 Performance Optimization Process

For any SQL that is reported as slow or is expected to run on large data:

1. **EXPLAIN the query** — capture the current execution plan
2. **Identify the bottleneck** — sequential scan? nested loop on large tables? sort spilling to disk?
3. **Propose the fix** — index, query rewrite, schema change
4. **Estimate the improvement** — expected rows scanned, memory used, execution time
5. **Note the trade-offs** — index storage cost, write overhead, query complexity
6. **Provide verification steps** — the EXPLAIN command to confirm the fix

### 15.2 Common Performance Anti-Patterns

| Anti-Pattern                           | Problem                                                                      | Fix                                                                   |
| -------------------------------------- | ---------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| `SELECT *` on wide tables              | Transfers unnecessary columns, prevents index-only scans                     | List only needed columns                                              |
| Function-wrapped WHERE columns         | Prevents index usage: `WHERE DATE(created_at) = ...`                         | Rewrite as range: `WHERE created_at >= ... AND created_at < ...`      |
| Leading wildcard LIKE (`LIKE '%term'`) | Cannot use B-tree index                                                      | Use full-text search; or reverse the column for suffix search         |
| Missing foreign key indexes            | Sequential scan on child table for every parent DELETE/UPDATE                | Index all FK columns                                                  |
| OFFSET-based deep pagination           | Database must scan and discard all offset rows                               | Use keyset/cursor pagination                                          |
| Correlated subqueries in SELECT list   | Executes once per output row                                                 | Rewrite as LEFT JOIN + GROUP BY                                       |
| `OR` across different columns          | `WHERE a = 1 OR b = 2` can't use a single composite index                    | UNION two indexed queries                                             |
| `IN` with large value list             | `WHERE id IN (1,2,3,...,10000)`                                              | Use a temporary table or JOIN                                         |
| `NOT IN` with nullable subquery        | `WHERE id NOT IN (SELECT nullable_col FROM ...)` — returns empty if any NULL | Use `NOT EXISTS`                                                      |
| Implicit type conversion               | `WHERE varchar_col = 123` — index on varchar_col is not used                 | Match types: `WHERE varchar_col = '123'`                              |
| Missing LIMIT on EXISTS-check queries  | `SELECT COUNT(*)` to check existence                                         | `SELECT 1 WHERE EXISTS (...)` — stops at first match                  |
| N+1 queries (application loops)        | Application executes a query per row                                         | Use JOIN, batch IN, or subquery to fetch everything in one round trip |

### 15.3 Query Rewrite Patterns

**OR → UNION:**

```sql
-- Instead of (can't use composite index effectively):
SELECT * FROM users WHERE email = :email OR username = :username;

-- Use (each branch uses its own index):
SELECT * FROM users WHERE email = :email
UNION
SELECT * FROM users WHERE username = :username AND email != :email;
```

**COUNT(*) → EXISTS:**

```sql
-- Instead of (scans all matching rows):
SELECT COUNT(*) FROM orders WHERE user_id = :uid AND status = 'processing';
-- If you just need to know "any processing orders?":
SELECT 1 FROM orders WHERE user_id = :uid AND status = 'processing' LIMIT 1;
-- Or in application code:
SELECT EXISTS(SELECT 1 FROM orders WHERE user_id = :uid AND status = :status);
```

**DISTINCT with large results → GROUP BY:**

```sql
-- Instead of:
SELECT DISTINCT ON (user_id) user_id, created_at
FROM orders
ORDER BY user_id, created_at DESC;

-- Same thing, more explicit (for PostgreSQL DISTINCT ON):
SELECT DISTINCT ON (user_id) user_id, created_at
FROM orders
ORDER BY user_id, created_at DESC;
-- Or use ROW_NUMBER() for cross-dialect portability:
```

**Multiple JOINs with aggregation:**

```sql
-- Instead of joining 5 tables then aggregating (duplicate-counting risk):
SELECT u.name, COUNT(o.id), COUNT(oi.id), COUNT(p.id)
FROM users u
LEFT JOIN orders o ON ...
LEFT JOIN order_items oi ON ...
LEFT JOIN products p ON ...
GROUP BY u.name;

-- Aggregate each relationship separately:
WITH user_order_counts AS (
    SELECT user_id, COUNT(*) AS order_count FROM orders GROUP BY user_id
),
user_item_counts AS (
    SELECT o.user_id, COUNT(*) AS item_count
    FROM order_items oi JOIN orders o ON o.id = oi.order_id
    GROUP BY o.user_id
)
SELECT u.name, COALESCE(uoc.order_count, 0), COALESCE(uic.item_count, 0)
FROM users u
LEFT JOIN user_order_counts uoc ON uoc.user_id = u.id
LEFT JOIN user_item_counts uic ON uic.user_id = u.id;
```

---

## 16. Security Paradigm

### 16.1 SQL Injection Prevention (MANDATORY)

**Rule: Never concatenate user input into SQL strings. Ever.**

```sql
-- ❌ WRONG — SQL injection vulnerable
email = request.form['email']
sql = f"SELECT * FROM users WHERE email = '{email}'"
cursor.execute(sql)

-- ✅ CORRECT — parameterized query
email = request.form['email']
cursor.execute(
    "SELECT id, email, full_name FROM users WHERE email = ?",
    (email,)
)
```

### 16.2 Parameterization by Language/Driver

**Python sqlite3:**

```python
import sqlite3
conn = sqlite3.connect('app.db')
conn.execute("PRAGMA foreign_keys = ON")  # Always enable!

# Positional parameters (?)
cursor.execute(
    "SELECT id, email FROM users WHERE email = ? AND is_active = ?",
    (email, True)
)

# Named parameters (:name)
cursor.execute(
    "SELECT id, email FROM users WHERE email = :email AND is_active = :active",
    {"email": email, "active": True}
)

# Multiple rows
cursor.executemany(
    "INSERT INTO users (email, full_name) VALUES (?, ?)",
    [("alice@example.com", "Alice"), ("bob@example.com", "Bob")]
)
```

**Psycopg (PostgreSQL):**

```python
import psycopg
from psycopg import sql

conn = psycopg.connect("dbname=app user=app password=secret")

# Positional (%s) — Psycopg always uses %s, never ?
cursor.execute(
    "SELECT id, email FROM users WHERE email = %s AND is_active = %s",
    (email, True)
)

# Named (%(name)s)
cursor.execute(
    "SELECT id, email FROM users WHERE email = %(email)s",
    {"email": email}
)

# Dynamic identifiers (table/column names) — use sql.Identifier to escape
table_name = "users"  # or from trusted config, not user input
cursor.execute(
    sql.SQL("SELECT id, email FROM {} WHERE email = %s").format(sql.Identifier(table_name)),
    (email,)
)

# Batch insert with executemany
cursor.executemany(
    "INSERT INTO users (email, full_name) VALUES (%s, %s)",
    [("alice@example.com", "Alice"), ("bob@example.com", "Bob")]
)
```

**node-postgres:**

```javascript
const { Client } = require('pg');
const client = new Client({ /* config */ });
await client.connect();

// Positional ($1, $2, ...)
const result = await client.query(
    'SELECT id, email FROM users WHERE email = $1 AND is_active = $2',
    [email, true]
);

// Named with pg-promise
const result = await db.query(
    'SELECT id, email FROM users WHERE email = ${email}',
    { email }
);

// Batch insert
const values = users.map((_, i) => `($${i*2+1}, $${i*2+2})`).join(',');
const params = users.flatMap(u => [u.email, u.fullName]);
await client.query(
    `INSERT INTO users (email, full_name) VALUES ${values}`,
    params
);
```

**SQLAlchemy Core (Python):**

```python
from sqlalchemy import text, create_engine

engine = create_engine('postgresql://user:pass@localhost/db')

with engine.connect() as conn:
    # text() with named parameters
    result = conn.execute(
        text("SELECT id, email FROM users WHERE email = :email"),
        {"email": email}
    )

    # text() with positional parameters
    result = conn.execute(
        text("SELECT id, email FROM users WHERE email = :email"),
        [email]  # or (email,) for positional
    )

    # For dynamic table/column names: use literal_column with allow-list validation
    # Never pass user input directly as identifiers
```

**Java JDBC:**

```java
String email = request.getParameter("email");
String sql = "SELECT id, email, full_name FROM users WHERE email = ?";
PreparedStatement pstmt = connection.prepareStatement(sql);
pstmt.setString(1, email);
ResultSet rs = pstmt.executeQuery();
```

**Go database/sql:**

```go
import "database/sql"

email := r.URL.Query().Get("email")
row := db.QueryRow(
    "SELECT id, email, full_name FROM users WHERE email = ?",
    email,  // MySQL/SQLite use ?; PostgreSQL uses $1, $2...
)

// For PostgreSQL with pgx:
row := db.QueryRow(
    ctx,
    "SELECT id, email, full_name FROM users WHERE email = $1",
    email,
)
```

### 16.3 Dynamic Identifiers (Table/Column Names)

When you genuinely need dynamic table names or column names (sort column, filter column):

```python
# ✅ Correct: allow-list validation
ALLOWED_SORT_COLUMNS = {"id", "email", "full_name", "created_at"}
ALLOWED_SORT_DIRECTIONS = {"ASC", "DESC"}

def get_users(sort_by: str, sort_dir: str):
    if sort_by not in ALLOWED_SORT_COLUMNS:
        raise ValueError(f"Invalid sort column: {sort_by}")
    if sort_dir.upper() not in ALLOWED_SORT_DIRECTIONS:
        raise ValueError(f"Invalid sort direction: {sort_dir}")

    # Safe to use validated identifiers in query construction
    query = f"SELECT id, email, full_name FROM users ORDER BY {sort_by} {sort_dir} LIMIT 100"
    cursor.execute(query)  # No user input in parameters, only validated strings
```

```python
# ✅ Correct: Psycopg with sql.Identifier for safe identifier quoting
from psycopg import sql

ALLOWED_TABLES = {"users", "orders", "products"}

def query_table(table_name, email):
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Invalid table: {table_name}")
    query = sql.SQL("SELECT * FROM {} WHERE email = %s").format(
        sql.Identifier(table_name)
    )
    cursor.execute(query, (email,))
```

### 16.4 Least Privilege

1. Application database users should have minimum necessary privileges.
2. Use read-only connections for read-only operations.
3. Different microservices should use different database users with scoped permissions.
4. Consider using views to restrict column access:
   
   ```sql
   CREATE VIEW public_user_profiles AS
   SELECT id, full_name, avatar_url, created_at
   FROM users
   WHERE is_active = true;
   -- Revoke direct users table access; grant SELECT on view
   ```

### 16.5 Sensitive Data

1. Never log raw SQL with bound parameter values in production (the values may contain PII).
2. Hash passwords with bcrypt/scrypt/argon2 — never store plaintext.
3. Encrypt sensitive columns at rest where required (PCI-DSS, GDPR, HIPAA):
   - PostgreSQL: `pgcrypto` extension
   - MySQL: `AES_ENCRYPT()` / `AES_DECRYPT()` (with key management caveats)
   - Application-level encryption is preferred for better key management

---

## 17. Migration Paradigm

### 17.1 Migration File Structure

```sql
-- ============================================================
-- Migration: Add user preferences table
-- Version: 20240612_01
-- Author: sql-skill
-- Description: Create user_preferences table for storing
--              per-user UI/notification settings
-- ============================================================

-- ==================== UP MIGRATION ====================

-- Step 1: Create the table
CREATE TABLE IF NOT EXISTS user_preferences (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id     BIGINT NOT NULL,
    theme       VARCHAR(20) NOT NULL DEFAULT 'light'
                CHECK (theme IN ('light', 'dark', 'system')),
    language    VARCHAR(10) NOT NULL DEFAULT 'zh-CN',
    timezone    VARCHAR(50) NOT NULL DEFAULT 'Asia/Shanghai',
    notifications_enabled BOOLEAN NOT NULL DEFAULT true,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_user_preferences_user UNIQUE (user_id),
    CONSTRAINT fk_user_preferences_user FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Step 2: Add index
CREATE INDEX idx_user_preferences_theme ON user_preferences(theme);

-- Step 3: Backfill for existing users
INSERT INTO user_preferences (user_id)
SELECT id FROM users
WHERE id NOT IN (SELECT user_id FROM user_preferences);

-- ==================== DOWN MIGRATION ====================
-- To roll back:
-- DROP TABLE IF EXISTS user_preferences CASCADE;

-- ==================== NOTES ====================
-- Locking risk: Low. This is a new table; no existing queries are affected.
-- Data risk: None. No existing data is altered.
-- Rollback: Safe. The DROP TABLE is clean and complete.
```

### 17.2 Safe Migration Patterns

**Adding a nullable column (safe, instant on most databases):**

```sql
-- UP
ALTER TABLE users ADD COLUMN phone VARCHAR(50);

-- DOWN
ALTER TABLE users DROP COLUMN phone;
```

**Adding a NOT NULL column with default (database-specific):**

```sql
-- PostgreSQL 11+ (instant — default stored in catalog)
ALTER TABLE orders ADD COLUMN source VARCHAR(20) NOT NULL DEFAULT 'web';

-- MySQL (full table rebuild for NOT NULL with default in older versions)
ALTER TABLE orders ADD COLUMN source VARCHAR(20) NOT NULL DEFAULT 'web', ALGORITHM=INPLACE, LOCK=NONE;

-- SQL Server (with constraint named)
ALTER TABLE orders ADD source VARCHAR(20) NOT NULL CONSTRAINT df_orders_source DEFAULT 'web';
```

**Adding a column with backfill (batched):**

```sql
-- Don't do this on a 100M-row table:
-- ALTER TABLE orders ADD COLUMN gst_amount NUMERIC(12,2) NOT NULL DEFAULT 0;

-- Instead, batch it:
-- Step 1: Add as nullable (instant)
ALTER TABLE orders ADD COLUMN gst_amount NUMERIC(12,2);

-- Step 2: Backfill in batches from application or script
-- (pseudocode for batch update)
-- for batch in range(0, total_rows, 10000):
--     UPDATE orders SET gst_amount = total_amount * 0.05
--     WHERE id BETWEEN batch_start AND batch_end
--       AND gst_amount IS NULL;
--     COMMIT;
--     sleep(0.1);  -- let replication catch up and release locks

-- Step 3: Set NOT NULL after backfill
ALTER TABLE orders ALTER COLUMN gst_amount SET NOT NULL;
```

**Changing column type (high risk — requires full table rewrite):**

- For large tables, prefer: add new column → backfill → switch reads → drop old column
- Use tools like `pt-online-schema-change` (MySQL) or follow the expand-contract pattern

**Adding an index on a large table:**

```sql
-- PostgreSQL: CONCURRENTLY avoids locking writes
CREATE INDEX CONCURRENTLY idx_large_table_col ON large_table(column);

-- MySQL: Use ALGORITHM=INPLACE
ALTER TABLE large_table ADD INDEX idx_large_table_col (column), ALGORITHM=INPLACE, LOCK=NONE;

-- SQL Server: ONLINE=ON (Enterprise Edition only)
CREATE INDEX idx_large_table_col ON large_table(column) WITH (ONLINE = ON);
```

### 17.3 Migration Checklist

Before shipping a migration, verify:

- [ ] UP migration is idempotent (can be re-run safely)
- [ ] DOWN migration exists and is tested
- [ ] Impact on large tables is assessed (>1M rows)
- [ ] Locking duration is estimated (will it block writes? reads?)
- [ ] Default values are correct for existing rows
- [ ] New NOT NULL constraints won't fail on existing data
- [ ] Index creation is CONCURRENTLY/ONLINE where available
- [ ] Foreign key constraints are validatable against existing data
- [ ] Application code handles the transitional state (both old and new schema)
- [ ] Database backup is recent before running migration

---

## 18. Testing Paradigm

### 18.1 SQL Test Categories

1. **Schema tests**: Verify tables, columns, types, constraints exist as expected
2. **Data integrity tests**: Verify constraints prevent invalid data
3. **Query correctness tests**: Verify queries return expected results
4. **Performance tests**: Verify queries use expected execution plans
5. **Migration tests**: Verify up/down migrations work correctly
6. **Concurrency tests**: Verify transactions behave correctly under contention

### 18.2 Schema Testing

```sql
-- Test: Primary key exists
SELECT EXISTS (
    SELECT 1 FROM information_schema.table_constraints
    WHERE table_name = 'users'
      AND constraint_type = 'PRIMARY KEY'
) AS has_pk;

-- Test: Column exists with correct type (PostgreSQL)
SELECT EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_name = 'users'
      AND column_name = 'email'
      AND data_type = 'character varying'
      AND is_nullable = 'NO'
) AS has_email_not_null;

-- Test: Index exists (PostgreSQL)
SELECT EXISTS (
    SELECT 1 FROM pg_indexes
    WHERE tablename = 'users' AND indexname = 'idx_users_email'
) AS has_email_index;

-- Test: Foreign key exists (any database)
SELECT EXISTS (
    SELECT 1 FROM information_schema.table_constraints
    WHERE table_name = 'order_items'
      AND constraint_name = 'fk_order_items_orders'
      AND constraint_type = 'FOREIGN KEY'
) AS has_fk;
```

### 18.3 Constraint Enforcement Testing

```sql
-- Test: NOT NULL constraint
-- Should fail:
INSERT INTO users (email, full_name)
VALUES (NULL, 'Test User');
-- Expected: ERROR - null value in column "email" violates not-null constraint

-- Test: UNIQUE constraint
INSERT INTO users (email, full_name) VALUES ('test@example.com', 'Test User');
INSERT INTO users (email, full_name) VALUES ('test@example.com', 'Another User');
-- Expected: ERROR - duplicate key value violates unique constraint

-- Test: CHECK constraint
INSERT INTO products (sku, name, unit_price, stock_quantity, category_id)
VALUES ('SKU-001', 'Test', -10, 0, 1);
-- Expected: ERROR - check constraint violation (unit_price >= 0)

-- Test: FOREIGN KEY constraint
INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price)
VALUES (999999, 1, 1, 10, 10);
-- Expected: ERROR - insert or update on table violates foreign key constraint
```

### 18.4 Query Correctness Testing

```python
# Test helper pattern (Python)
def test_get_active_users():
    """Verify that only active, non-deleted users are returned."""

    # Setup: create active and inactive users
    cursor.execute("INSERT INTO users (email, full_name, is_active) VALUES (%s, %s, %s)",
                   ("active@test.com", "Active User", True))
    cursor.execute("INSERT INTO users (email, full_name, is_active) VALUES (%s, %s, %s)",
                   ("inactive@test.com", "Inactive User", False))

    # Execute query under test
    cursor.execute("SELECT email FROM users WHERE is_active = true")
    results = cursor.fetchall()

    # Assert
    emails = [row[0] for row in results]
    assert "active@test.com" in emails
    assert "inactive@test.com" not in emails
```

### 18.5 Query Plan Testing

```sql
-- Verify that a specific index is used (not a sequential scan)
SET enable_seqscan = off;  -- PostgreSQL: force index usage to verify it exists

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, email FROM users
WHERE email = 'test@example.com' AND is_active = true;

-- Expected plan:
-- Index Scan using idx_users_email on users (cost=... rows=1)
--   Index Cond: (email = 'test@example.com')
--   Filter: (is_active = true)

SET enable_seqscan = on;  -- Restore default
```

### 18.6 Migration Testing

```python
def test_migration_up_down():
    """Verify migration is fully reversible."""
    # Run up migration
    run_migration("20240612_01_add_user_preferences.up.sql")

    # Verify table exists
    cursor.execute("""
        SELECT EXISTS (
            SELECT 1 FROM information_schema.tables
            WHERE table_name = 'user_preferences'
        )
    """)
    assert cursor.fetchone()[0] is True

    # Run down migration
    run_migration("20240612_01_add_user_preferences.down.sql")

    # Verify table is gone
    cursor.execute("""
        SELECT EXISTS (
            SELECT 1 FROM information_schema.tables
            WHERE table_name = 'user_preferences'
        )
    """)
    assert cursor.fetchone()[0] is False
```

---

## 19. Review Checklist

This is the mandatory checklist for AI and human reviewers of SQL code.

### Schema Review

- [ ] Every table has a PRIMARY KEY
- [ ] PRIMARY KEY uses appropriate type (BIGINT/UUID vs natural key)
- [ ] All FOREIGN KEY relationships are declared
- [ ] All FOREIGN KEY columns are indexed
- [ ] NOT NULL constraints are used for required columns
- [ ] UNIQUE constraints cover all natural keys
- [ ] CHECK constraints enforce domain rules (positive amounts, valid enums)
- [ ] DEFAULT values are sensible
- [ ] Column types are appropriate (numeric for money, timestamptz for timestamps, text for variable strings)
- [ ] Naming conventions are consistent (snake_case, meaningful names)

### Query Review

- [ ] Database dialect is explicitly identified
- [ ] No `SELECT *` (unless justified)
- [ ] Explicit column list in all INSERT statements
- [ ] WHERE clause is sargable (no functions on indexed columns)
- [ ] LIMIT is present (or full scan is explicitly justified)
- [ ] Joins use explicit JOIN syntax (not comma-style)
- [ ] LEFT JOIN conditions on the right table are in ON clause, not WHERE
- [ ] Anti-joins use NOT EXISTS or LEFT JOIN + IS NULL (not NOT IN with nullable columns)
- [ ] NULL semantics are correct (IS NULL / IS NOT NULL, not = NULL)
- [ ] ORDER BY is present when order matters
- [ ] CTE vs subquery choice is deliberate and explained
- [ ] Window functions are used where appropriate (instead of self-joins)

### Transaction Review

- [ ] Multi-table writes are wrapped in explicit transactions
- [ ] Transaction isolation level is appropriate for the use case
- [ ] Failure/rollback strategy is documented
- [ ] Lock order is consistent to prevent deadlocks
- [ ] Optimistic locking is used where concurrent conflicts are likely
- [ ] Retry logic is present for serialization failures

### Performance Review

- [ ] EXPLAIN plan is provided for performance-critical queries
- [ ] Indexes are justified by specific query patterns
- [ ] No redundant or unused indexes
- [ ] Composite index column order follows equality → range → sort
- [ ] Large-table operations are batched
- [ ] Deep pagination uses keyset/cursor pattern (not high OFFSET)

### Security Review

- [ ] No string concatenation of user input into SQL
- [ ] All parameters use parameterized queries with correct placeholder syntax
- [ ] Dynamic identifiers (table/column names) use allow-list validation
- [ ] No raw passwords or secrets in SQL files
- [ ] Application database user has least-privilege permissions

### Migration Review

- [ ] UP and DOWN migrations are both provided
- [ ] DOWN migration has been tested
- [ ] Impact on large tables is assessed
- [ ] Locking risk is documented
- [ ] Idempotency (safe re-run) is verified
- [ ] Default values handle existing data correctly
- [ ] Index creation is CONCURRENTLY/ONLINE where applicable

---

## 20. Anti-Patterns and Fixes

### 20.1 Schema Anti-Patterns

| Anti-Pattern                 | Example                                                                          | Problem                                                 | Fix                                                                                |
| ---------------------------- | -------------------------------------------------------------------------------- | ------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| No primary key               | `CREATE TABLE logs (msg TEXT, ts TIMESTAMP);`                                    | No way to uniquely identify rows; poor performance      | Always add a PK: `id BIGINT GENERATED AS IDENTITY PRIMARY KEY`                     |
| VARCHAR(255) for everything  | `name VARCHAR(255), email VARCHAR(255), phone VARCHAR(255), status VARCHAR(255)` | No constraint on actual data size; no domain validation | Use appropriate lengths and types: `VARCHAR(200)`, `VARCHAR(50)`, `phone_t` domain |
| CSV in a column              | `tags VARCHAR(1000) -- "tag1,tag2,tag3"`                                         | Unqueryable; can't enforce individual tag uniqueness    | Use a junction table or array type (PostgreSQL) or JSON                            |
| EAV (Entity-Attribute-Value) | `entity_attributes(entity_id, attr_name, attr_value)`                            | Unqueryable without pivoting; no type safety            | Use proper columns or JSONB for truly dynamic attributes                           |
| FLOAT for money              | `amount FLOAT`                                                                   | Rounding errors; `0.1 + 0.2 != 0.3`                     | Use `NUMERIC(19,4)` or `DECIMAL(19,4)`                                             |
| Implicit defaults            | Not specifying DEFAULT for boolean/status columns                                | NULL meaning is ambiguous                               | Explicit DEFAULT: `is_active BOOLEAN NOT NULL DEFAULT true`                        |
| Reserved word identifiers    | `CREATE TABLE order (id INT, group VARCHAR);`                                    | Requires quoting everywhere; error-prone                | Avoid reserved words: `orders`, `group_name`                                       |

### 20.2 Query Anti-Patterns

| Anti-Pattern                                        | Example                                                                        | Problem                                                              | Fix                                                                                       |
| --------------------------------------------------- | ------------------------------------------------------------------------------ | -------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| SQL injection via string formatting                 | `f"SELECT * FROM users WHERE email = '{email}'"`                               | Attacker can execute arbitrary SQL                                   | Use parameterized queries                                                                 |
| SELECT *                                            | `SELECT * FROM users WHERE id = ?`                                             | Transfers unnecessary data; breaks if columns change                 | List columns: `SELECT id, email, full_name FROM users WHERE id = ?`                       |
| Function on indexed column                          | `WHERE DATE(created_at) = '2024-01-01'`                                        | Prevents index usage                                                 | `WHERE created_at >= '2024-01-01' AND created_at < '2024-01-02'`                          |
| Leading wildcard                                    | `WHERE name LIKE '%search_term%'`                                              | B-tree index useless                                                 | Use full-text search; or use trigram index                                                |
| Implicit join                                       | `FROM a, b WHERE a.id = b.a_id`                                                | Error-prone; hard to distinguish INNER from CROSS JOIN               | Explicit `FROM a INNER JOIN b ON ...`                                                     |
| N+1 queries                                         | Loop: `for user in users: SELECT COUNT(*) FROM orders WHERE user_id = user.id` | 101 queries instead of 1                                             | One query: `SELECT user_id, COUNT(*) FROM orders WHERE user_id IN (...) GROUP BY user_id` |
| NOT IN with NULLs                                   | `WHERE id NOT IN (SELECT user_id FROM ...)`                                    | If subquery returns NULL, entire NOT IN returns false (empty result) | Use `WHERE NOT EXISTS (SELECT 1 FROM ... WHERE ...)`                                      |
| COUNT in EXISTS                                     | `SELECT COUNT(*) FROM orders WHERE user_id = ?` then check `count > 0`         | Counts all matching rows unnecessarily                               | `SELECT EXISTS(SELECT 1 FROM orders WHERE user_id = ? LIMIT 1)`                           |
| No tiebreaker in ORDER BY                           | `ORDER BY created_at DESC LIMIT 10 OFFSET 20`                                  | Rows with identical created_at shift between pages                   | `ORDER BY created_at DESC, id ASC LIMIT 10 OFFSET 20`                                     |
| Unnecessary DISTINCT                                | `SELECT DISTINCT user_id FROM orders`                                          | DISTINCT requires sort or hash; expensive on large sets              | Use `GROUP BY user_id` if aggregating, or ensure the query doesn't produce duplicates     |
| SELECT ... FOR UPDATE without LIMIT                 | `SELECT * FROM tasks WHERE status = 'pending' FOR UPDATE`                      | Locks many rows, blocks other workers                                | `SELECT * FROM tasks WHERE status = 'pending' LIMIT 10 FOR UPDATE SKIP LOCKED`            |
| Mixing aggregate and non-aggregate without GROUP BY | `SELECT user_id, COUNT(*) FROM orders`                                         | user_id is ambiguous (MySQL allows this by default; PG errors)       | `SELECT user_id, COUNT(*) FROM orders GROUP BY user_id`                                   |

### 20.3 Transaction Anti-Patterns

| Anti-Pattern                      | Example                                                             | Problem                                            | Fix                                                                 |
| --------------------------------- | ------------------------------------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------- |
| Auto-commit for multi-step writes | Two separate INSERTs without a transaction                          | Partial failure leaves inconsistent data           | Wrap in BEGIN...COMMIT                                              |
| Long-running transactions         | Transaction that includes HTTP calls, file I/O, or user interaction | Holds locks forever; blocks other transactions     | Keep transactions as short as possible; do I/O outside transactions |
| No retry on serialization failure | Catch and re-throw DB errors without retry                          | Transient failures cause unnecessary errors        | Retry with exponential backoff for SQLSTATE 40001                   |
| Inconsistent lock ordering        | Transaction A locks table X then Y; Transaction B locks Y then X    | Deadlock                                           | Always lock in a consistent order (e.g., alphabetical, or by ID)    |
| READ UNCOMMITTED for performance  | `SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED`                  | Dirty reads can cause incorrect business decisions | Use Read Committed (minimum); fix performance with indexes instead  |

---

## 21. Dialect-Specific Quick Reference

### 21.1 String Concatenation

| Dialect    | Operator/Function                    |
| ---------- | ------------------------------------ |
| PostgreSQL | `'a' \|\| 'b'` or `CONCAT('a', 'b')` |
| MySQL      | `CONCAT('a', 'b')`                   |
| SQLite     | `'a' \|\| 'b'`                       |
| SQL Server | `'a' + 'b'` or `CONCAT('a', 'b')`    |
| Oracle     | `'a' \|\| 'b'`                       |

### 21.2 Current Timestamp

| Dialect    | Function                               |
| ---------- | -------------------------------------- |
| PostgreSQL | `now()`, `CURRENT_TIMESTAMP`           |
| MySQL      | `NOW()`, `CURRENT_TIMESTAMP`           |
| SQLite     | `datetime('now')`, `CURRENT_TIMESTAMP` |
| SQL Server | `GETDATE()`, `CURRENT_TIMESTAMP`       |
| Oracle     | `SYSDATE`, `CURRENT_TIMESTAMP`         |

### 21.3 Boolean Values

| Dialect    | True                                        | False                                              |
| ---------- | ------------------------------------------- | -------------------------------------------------- |
| PostgreSQL | `TRUE`, `'t'`, `true`, `'yes'`, `'on'`, `1` | `FALSE`, `'f'`, `false`, `'no'`, `'off'`, `0`      |
| MySQL      | `TRUE`, `1`                                 | `FALSE`, `0` (stored as TINYINT)                   |
| SQLite     | `1`                                         | `0` (no native boolean)                            |
| SQL Server | `1` (bit type)                              | `0` (bit type)                                     |
| Oracle     | `1` (NUMBER(1))                             | `0` (NUMBER(1)) — no native boolean outside PL/SQL |

### 21.4 Date Arithmetic

| Operation        | PostgreSQL              | MySQL                    | SQLite                                | SQL Server                    | Oracle                  |
| ---------------- | ----------------------- | ------------------------ | ------------------------------------- | ----------------------------- | ----------------------- |
| Add 1 day        | `+ INTERVAL '1 day'`    | `+ INTERVAL 1 DAY`       | `datetime(..., '+1 day')`             | `DATEADD(day, 1, ...)`        | `+ 1`                   |
| Date diff (days) | `date1 - date2`         | `DATEDIFF(date2, date1)` | `julianday(date1) - julianday(date2)` | `DATEDIFF(day, date2, date1)` | `date1 - date2`         |
| Extract year     | `EXTRACT(YEAR FROM ts)` | `YEAR(ts)`               | `strftime('%Y', ts)`                  | `YEAR(ts)`                    | `EXTRACT(YEAR FROM ts)` |

### 21.5 LIMIT Syntax

| Dialect     | Syntax                                 |
| ----------- | -------------------------------------- |
| PostgreSQL  | `LIMIT n OFFSET m`                     |
| MySQL       | `LIMIT m, n` or `LIMIT n OFFSET m`     |
| SQLite      | `LIMIT n OFFSET m`                     |
| SQL Server  | `OFFSET m ROWS FETCH NEXT n ROWS ONLY` |
| Oracle 12c+ | `OFFSET m ROWS FETCH NEXT n ROWS ONLY` |

### 21.6 Auto-Increment Primary Key

| Dialect             | DDL                                                                    |
| ------------------- | ---------------------------------------------------------------------- |
| PostgreSQL          | `id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`                   |
| PostgreSQL (legacy) | `id SERIAL PRIMARY KEY`                                                |
| MySQL               | `id BIGINT AUTO_INCREMENT PRIMARY KEY`                                 |
| SQLite              | `id INTEGER PRIMARY KEY` (alias for rowid, auto-assigned)              |
| SQLite (explicit)   | `id INTEGER PRIMARY KEY AUTOINCREMENT`                                 |
| SQL Server          | `id BIGINT IDENTITY(1,1) PRIMARY KEY`                                  |
| Oracle 12c+         | `id NUMBER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY`               |
| Oracle (legacy)     | `id NUMBER PRIMARY KEY` + `CREATE SEQUENCE seq START WITH 1` + trigger |

### 21.7 UPSERT

| Dialect         | Syntax                                                                       |
| --------------- | ---------------------------------------------------------------------------- |
| PostgreSQL 9.5+ | `INSERT INTO t (...) VALUES (...) ON CONFLICT (key) DO UPDATE SET ...`       |
| SQLite 3.24+    | `INSERT INTO t (...) VALUES (...) ON CONFLICT (key) DO UPDATE SET ...`       |
| MySQL           | `INSERT INTO t (...) VALUES (...) ON DUPLICATE KEY UPDATE col = VALUES(col)` |
| SQL Server      | `MERGE ... WHEN MATCHED ... WHEN NOT MATCHED ...`                            |
| Oracle          | `MERGE ... WHEN MATCHED ... WHEN NOT MATCHED ...`                            |

### 21.8 RETURNING (or equivalent)

| Dialect      | Syntax                                                             |
| ------------ | ------------------------------------------------------------------ |
| PostgreSQL   | `INSERT ... RETURNING id, created_at`                              |
| SQLite 3.35+ | `INSERT ... RETURNING id, created_at`                              |
| SQL Server   | `INSERT ... OUTPUT INSERTED.id, INSERTED.created_at`               |
| MySQL        | Not supported; use `LAST_INSERT_ID()` + separate SELECT            |
| Oracle       | `INSERT ... RETURNING id, created_at INTO :bind_var` (PL/SQL only) |

---

## 22. SQL Code Example Library

This section provides reusable, production-quality SQL patterns for common tasks.

### 22.1 Order Creation Transaction (PostgreSQL)

```sql
-- Complete order creation with inventory check
BEGIN ISOLATION LEVEL READ COMMITTED;

-- Step 1: Create the order
INSERT INTO orders (order_number, user_id, status, subtotal, tax_amount, shipping_amount, total_amount, currency, shipping_address)
VALUES (:order_number, :user_id, 'pending', :subtotal, :tax, :shipping, :total, 'CNY', :shipping_address)
RETURNING id;

-- Step 2: Insert order items and update inventory
-- For each item in the order:
INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price)
VALUES (:order_id, :product_id, :quantity, :unit_price, :quantity * :unit_price);

UPDATE products
SET stock_quantity = stock_quantity - :quantity,
    updated_at = now()
WHERE id = :product_id
  AND stock_quantity >= :quantity
  AND is_active = true;

-- Check that the UPDATE affected a row; if not, ROLLBACK (out of stock)

-- Step 3: Confirm order
UPDATE orders
SET status = 'confirmed', updated_at = now()
WHERE id = :order_id;

COMMIT;
-- On any error: ROLLBACK;
```

### 22.2 Inventory Deduction with Optimistic Locking (PostgreSQL)

```sql
-- Safe inventory deduction with version-based optimistic locking
WITH target AS (
    SELECT id, stock_quantity, version
    FROM products
    WHERE id = :product_id AND is_active = true
)
UPDATE products
SET stock_quantity = stock_quantity - :requested_qty,
    version = version + 1,
    updated_at = now()
FROM target
WHERE products.id = target.id
  AND products.version = :expected_version
  AND target.stock_quantity >= :requested_qty
RETURNING products.id, products.stock_quantity, products.version;

-- If zero rows returned: either out of stock or version mismatch → retry
```

### 22.3 Pagination Patterns

**Offset-based (small to medium result sets):**

```sql
-- Page 3, 20 items per page
SELECT id, email, full_name, created_at
FROM users
WHERE is_active = true
ORDER BY created_at DESC, id ASC
LIMIT 20 OFFSET 40;
```

**Keyset/cursor-based (large result sets, infinite scroll):**

```sql
-- First page
SELECT id, email, full_name, created_at
FROM users
WHERE is_active = true
ORDER BY created_at DESC, id ASC
LIMIT 21;  -- Fetch one extra to know if there's a next page

-- Next page (using last seen values: created_at='2024-06-01T10:00:00Z', id=12345)
SELECT id, email, full_name, created_at
FROM users
WHERE is_active = true
  AND (created_at, id) < ('2024-06-01 10:00:00+00', 12345)
ORDER BY created_at DESC, id ASC
LIMIT 21;
```

### 22.4 Deduplication (Keep Latest)

```sql
-- Remove duplicate emails, keeping the most recently updated row
WITH ranked AS (
    SELECT
        id,
        email,
        ROW_NUMBER() OVER (PARTITION BY email ORDER BY updated_at DESC, id DESC) AS rn
    FROM users
)
DELETE FROM users
WHERE id IN (
    SELECT id FROM ranked WHERE rn > 1
);
-- WARNING: Always backup or soft-delete before hard-deleting duplicates
```

### 22.5 Hierarchical Query (Category Tree)

```sql
-- Full category tree with paths (PostgreSQL / MySQL 8+ / SQLite / SQL Server / Oracle)
WITH RECURSIVE tree AS (
    -- Root categories
    SELECT id, name, parent_id, name AS path, 1 AS depth
    FROM categories
    WHERE parent_id IS NULL

    UNION ALL

    -- Child categories
    SELECT c.id, c.name, c.parent_id,
           tree.path || ' > ' || c.name,
           tree.depth + 1
    FROM categories AS c
    INNER JOIN tree ON c.parent_id = tree.id
)
SELECT * FROM tree ORDER BY path;
```

### 22.6 Running Totals and Moving Averages

```sql
-- Daily revenue with 7-day moving average
SELECT
    order_date,
    daily_revenue,
    AVG(daily_revenue) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS moving_avg_7d,
    SUM(daily_revenue) OVER (
        ORDER BY order_date
        ROWS UNBOUNDED PRECEDING
    ) AS cumulative_revenue
FROM (
    SELECT
        DATE(created_at) AS order_date,
        SUM(total_amount) AS daily_revenue
    FROM orders
    WHERE status NOT IN ('cancelled', 'refunded')
    GROUP BY DATE(created_at)
) AS daily_stats
ORDER BY order_date;
```

### 22.7 JSON Query Examples

**PostgreSQL (jsonb):**

```sql
-- Extract shipping city from JSON
SELECT
    id,
    order_number,
    shipping_address ->> 'city' AS city,
    shipping_address ->> 'province' AS province
FROM orders
WHERE shipping_address @> '{"city": "Shenzhen"}';

-- Update nested JSON field
UPDATE orders
SET shipping_address = jsonb_set(shipping_address, '{phone}', '"13800138000"')
WHERE id = :order_id;
```

**MySQL 8.0+:**

```sql
-- Extract shipping city from JSON
SELECT
    id,
    order_number,
    shipping_address->>'$.city' AS city,
    shipping_address->>'$.province' AS province
FROM orders
WHERE JSON_CONTAINS(shipping_address->'$.city', '"Shenzhen"');

-- Update nested JSON field
UPDATE orders
SET shipping_address = JSON_SET(shipping_address, '$.phone', '13800138000')
WHERE id = :order_id;
```

### 22.8 Bulk Operations

**Batch delete (avoid long locks):**

```sql
-- Delete expired sessions in batches of 1000
-- Run in a loop from application until 0 rows affected
DELETE FROM sessions
WHERE id IN (
    SELECT id FROM sessions
    WHERE expires_at < now() - INTERVAL '7 days'
    LIMIT 1000
);
```

**Batch update with progress tracking:**

```sql
-- Backfill in batches (application-controlled loop)
UPDATE products
SET search_vector = to_tsvector('english', coalesce(name, '') || ' ' || coalesce(description, ''))
WHERE id IN (
    SELECT id FROM products
    WHERE search_vector IS NULL
    LIMIT 5000
);
```

---

## 23. Application-Layer Parameterized Query Examples

### 23.1 Python sqlite3 (Complete Pattern)

```python
import sqlite3
from contextlib import contextmanager

@contextmanager
def get_db():
    conn = sqlite3.connect('app.db')
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class UserRepository:
    """Safe data access with parameterized queries."""

    @staticmethod
    def get_by_email(email: str) -> dict | None:
        with get_db() as conn:
            row = conn.execute(
                "SELECT id, email, full_name, is_active, created_at "
                "FROM users WHERE email = ? AND deleted_at IS NULL",
                (email,)
            ).fetchone()
            return dict(row) if row else None

    @staticmethod
    def create(email: str, full_name: str) -> dict:
        with get_db() as conn:
            cursor = conn.execute(
                "INSERT INTO users (email, full_name) VALUES (?, ?)",
                (email, full_name)
            )
            return {"id": cursor.lastrowid, "email": email, "full_name": full_name}

    @staticmethod
    def create_batch(users: list[tuple[str, str]]) -> int:
        with get_db() as conn:
            cursor = conn.executemany(
                "INSERT INTO users (email, full_name) VALUES (?, ?)",
                users
            )
            return cursor.rowcount

    @staticmethod
    def update_full_name(user_id: int, full_name: str) -> bool:
        with get_db() as conn:
            cursor = conn.execute(
                "UPDATE users SET full_name = ?, updated_at = datetime('now') WHERE id = ?",
                (full_name, user_id)
            )
            return cursor.rowcount > 0

    @staticmethod
    def search(keyword: str, limit: int = 50) -> list[dict]:
        with get_db() as conn:
            rows = conn.execute(
                "SELECT id, email, full_name FROM users "
                "WHERE full_name LIKE ? AND is_active = 1 AND deleted_at IS NULL "
                "ORDER BY created_at DESC LIMIT ?",
                (f"%{keyword}%", limit)
            ).fetchall()
            return [dict(r) for r in rows]
```

### 23.2 Psycopg / PostgreSQL (Complete Pattern)

```python
import psycopg
from psycopg.rows import dict_row
from psycopg import sql
from contextlib import contextmanager

DB_CONFIG = "host=localhost dbname=app user=app password=secret"

@contextmanager
def get_conn():
    conn = psycopg.connect(DB_CONFIG, row_factory=dict_row)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class OrderRepository:
    """Safe data access with parameterized queries — PostgreSQL."""

    @staticmethod
    def get_user_orders(user_id: int, status: str | None = None,
                        limit: int = 20, offset: int = 0) -> list[dict]:
        with get_conn() as conn:
            query = """
                SELECT id, order_number, status, total_amount, currency, created_at
                FROM orders
                WHERE user_id = %(user_id)s
                  AND deleted_at IS NULL
            """
            params = {"user_id": user_id, "limit": limit, "offset": offset}

            if status:
                query += " AND status = %(status)s"
                params["status"] = status

            query += " ORDER BY created_at DESC LIMIT %(limit)s OFFSET %(offset)s"

            return conn.execute(query, params).fetchall()

    @staticmethod
    def create_order(user_id: int, items: list[dict],
                     shipping_address: dict) -> dict:
        with get_conn() as conn:
            # Calculate totals
            subtotal = sum(item["quantity"] * item["unit_price"] for item in items)

            # Create order
            order = conn.execute("""
                INSERT INTO orders (order_number, user_id, status, subtotal,
                                    tax_amount, shipping_amount, total_amount,
                                    currency, shipping_address)
                VALUES (%(order_number)s, %(user_id)s, 'pending', %(subtotal)s,
                        0, 0, %(subtotal)s, 'CNY', %(shipping_address)s)
                RETURNING id, order_number, created_at
            """, {
                "order_number": f"ORD-{int(psycopg.sql.quote('now'))}",
                "user_id": user_id,
                "subtotal": subtotal,
                "shipping_address": psycopg.types.json.Json(shipping_address),
            }).fetchone()

            # Insert order items
            for item in items:
                conn.execute("""
                    INSERT INTO order_items (order_id, product_id, quantity,
                                             unit_price, total_price)
                    VALUES (%(order_id)s, %(product_id)s, %(quantity)s,
                            %(unit_price)s, %(total_price)s)
                """, {
                    "order_id": order["id"],
                    "product_id": item["product_id"],
                    "quantity": item["quantity"],
                    "unit_price": item["unit_price"],
                    "total_price": item["quantity"] * item["unit_price"],
                })

            return order
```

### 23.3 node-postgres (Complete Pattern)

```javascript
const { Pool } = require('pg');
const pool = new Pool({
    host: 'localhost',
    database: 'app',
    user: 'app',
    password: 'secret',
});

class UserRepository {
    /** Get user by email (safe — parameterized) */
    static async getByEmail(email) {
        const { rows } = await pool.query(
            `SELECT id, email, full_name, is_active, created_at
             FROM users
             WHERE email = $1 AND deleted_at IS NULL`,
            [email]
        );
        return rows[0] || null;
    }

    /** Create user (safe — parameterized) */
    static async create(email, fullName) {
        const { rows } = await pool.query(
            `INSERT INTO users (email, full_name)
             VALUES ($1, $2)
             RETURNING id, email, full_name, created_at`,
            [email, fullName]
        );
        return rows[0];
    }

    /** Batch create users */
    static async createBatch(users) {
        const client = await pool.connect();
        try {
            await client.query('BEGIN');
            const values = users
                .map((_, i) => `($${i * 2 + 1}, $${i * 2 + 2})`)
                .join(', ');
            const params = users.flatMap(u => [u.email, u.fullName]);
            const { rowCount } = await client.query(
                `INSERT INTO users (email, full_name) VALUES ${values}`,
                params
            );
            await client.query('COMMIT');
            return rowCount;
        } catch (e) {
            await client.query('ROLLBACK');
            throw e;
        } finally {
            client.release();
        }
    }

    /** Search with safe LIKE — parameterize the search term, not the SQL */
    static async search(keyword, limit = 50) {
        const { rows } = await pool.query(
            `SELECT id, email, full_name, created_at
             FROM users
             WHERE full_name ILIKE $1
               AND is_active = true
               AND deleted_at IS NULL
             ORDER BY created_at DESC
             LIMIT $2`,
            [`%${keyword}%`, limit]
        );
        return rows;
    }

    /** Safe dynamic sort — allow-list validation */
    static async list({ sortBy = 'created_at', sortDir = 'DESC', limit = 50, offset = 0 }) {
        const ALLOWED_SORT = ['id', 'email', 'full_name', 'created_at'];
        const ALLOWED_DIR = ['ASC', 'DESC'];

        if (!ALLOWED_SORT.includes(sortBy)) throw new Error(`Invalid sort: ${sortBy}`);
        if (!ALLOWED_DIR.includes(sortDir)) throw new Error(`Invalid direction: ${sortDir}`);

        const { rows } = await pool.query(
            `SELECT id, email, full_name, created_at
             FROM users
             WHERE deleted_at IS NULL
             ORDER BY ${sortBy} ${sortDir}
             LIMIT $1 OFFSET $2`,
            [limit, offset]
        );
        return rows;
    }
}
```

### 23.4 SQLAlchemy Core (Complete Pattern)

```python
from sqlalchemy import create_engine, text, MetaData, Table, Column, Integer, String, Numeric, DateTime, Boolean
from sqlalchemy.orm import Session

engine = create_engine('postgresql://user:pass@localhost/app')

# Safe: text() with bound parameters
def get_active_users(session: Session, limit: int = 100) -> list:
    result = session.execute(
        text(
            "SELECT id, email, full_name, created_at "
            "FROM users "
            "WHERE is_active = :is_active AND deleted_at IS NULL "
            "ORDER BY created_at DESC "
            "LIMIT :limit"
        ),
        {"is_active": True, "limit": limit}
    )
    return [row._asdict() for row in result]

# Safe: dynamic column in ORDER BY with allow-list
ALLOWED_SORT = {"id", "email", "full_name", "created_at"}
ALLOWED_DIR = {"ASC", "DESC"}

def get_users_sorted(session: Session, sort_by: str, sort_dir: str, limit: int = 100) -> list:
    if sort_by not in ALLOWED_SORT:
        raise ValueError(f"Invalid sort column: {sort_by}")
    if sort_dir.upper() not in ALLOWED_DIR:
        raise ValueError(f"Invalid sort direction: {sort_dir}")

    # Safe: sort_by and sort_dir are validated, not user-provided
    query = text(
        f"SELECT id, email, full_name, created_at "
        f"FROM users "
        f"WHERE deleted_at IS NULL "
        f"ORDER BY {sort_by} {sort_dir} "
        f"LIMIT :limit"
    )
    result = session.execute(query, {"limit": limit})
    return [row._asdict() for row in result]

# Unsafe example — DO NOT DO THIS:
# query = text(f"SELECT * FROM users WHERE email = '{email}'")  # SQL INJECTION!
```

---

## 24. AI Self-Check Before Final SQL

Before outputting any SQL to the user, the AI must run through this checklist internally:

### 24.1 Dialect Confirmation

1. Have I identified and stated the target database dialect?
2. If dialect is unknown, have I generated standard SQL and added a warning?
3. Have I avoided mixing dialect-specific features?

### 24.2 Schema Understanding

4. Do I know the table structure (columns, types, constraints)?
5. If I don't, have I stated my assumptions explicitly?

### 24.3 Query Quality

6. Have I listed explicit column names (not `SELECT *`)?
7. Is my WHERE clause sargable (no functions on indexed columns)?
8. Have I included a reasonable LIMIT (unless full result set is justified)?
9. Are my JOINs explicit (INNER JOIN, not comma joins)?
10. Have I handled NULL semantics correctly?
11. If ORDER BY matters, have I specified it with a tie-breaker column?

### 24.4 Security

12. Have I used parameterized query placeholders ($1, ?, %s, :name)?
13. Have I NOT concatenated any user input into the SQL string?
14. If using dynamic identifiers (table/column names), have I include allow-list validation code?

### 24.5 Transaction Safety

15. Have I wrapped multi-table modifications in explicit BEGIN/COMMIT?
16. Have I stated the isolation level and why it's appropriate?
17. Have I mentioned the rollback strategy for failure cases?
18. Have I considered concurrent access (pessimistic locking, optimistic locking, or retry)?

### 24.6 Performance

19. Do my proposed indexes serve specific query patterns (not "just in case")?
20. Have I considered the write overhead of each proposed index?
21. For large-table operations, have I recommended batching?
22. Have I provided an EXPLAIN command to verify the plan?

### 24.7 Migration Safety

23. Does this migration have an UP and a DOWN script?
24. Is the locking impact assessed?
25. Can the DOWN migration be safely executed?

### 24.8 Completeness

26. Have I provided a minimal, runnable example?
27. Have I added relevant comments to explain non-obvious decisions?
28. Have I specified the database version requirement if using version-dependent features?

If the answer to any of these is NO, I must either fix the SQL before outputting it, or explicitly state the trade-off/concession as a comment.

---

## 25. References

### Official Documentation

| Source                            | URL                                                                                      |
| --------------------------------- | ---------------------------------------------------------------------------------------- |
| PostgreSQL 18 Documentation       | https://www.postgresql.org/docs/current/                                                 |
| PostgreSQL SQL Language           | https://www.postgresql.org/docs/current/sql.html                                         |
| PostgreSQL CREATE TABLE           | https://www.postgresql.org/docs/current/sql-createtable.html                             |
| PostgreSQL Data Types             | https://www.postgresql.org/docs/current/datatype.html                                    |
| PostgreSQL Transaction Isolation  | https://www.postgresql.org/docs/current/transaction-iso.html                             |
| PostgreSQL Indexes                | https://www.postgresql.org/docs/current/indexes.html                                     |
| PostgreSQL EXPLAIN                | https://www.postgresql.org/docs/current/using-explain.html                               |
| PostgreSQL PREPARE                | https://www.postgresql.org/docs/current/sql-prepare.html                                 |
| MySQL 8.4 Reference Manual        | https://dev.mysql.com/doc/refman/8.4/en/                                                 |
| MySQL SQL Statements              | https://dev.mysql.com/doc/refman/8.4/en/sql-statements.html                              |
| MySQL Data Types                  | https://dev.mysql.com/doc/refman/8.4/en/data-types.html                                  |
| MySQL InnoDB Transaction Model    | https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html                    |
| MySQL Transaction Isolation       | https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html         |
| MySQL EXPLAIN                     | https://dev.mysql.com/doc/refman/8.4/en/explain.html                                     |
| SQLite Documentation              | https://www.sqlite.org/docs.html                                                         |
| SQLite SQL Language               | https://www.sqlite.org/lang.html                                                         |
| SQLite CREATE TABLE               | https://www.sqlite.org/lang_createtable.html                                             |
| SQLite Query Planner              | https://www.sqlite.org/queryplanner.html                                                 |
| SQLite Transactions               | https://www.sqlite.org/lang_transaction.html                                             |
| SQLite PRAGMA                     | https://www.sqlite.org/pragma.html                                                       |
| SQLite WAL                        | https://www.sqlite.org/wal.html                                                          |
| SQL Server Transact-SQL Reference | https://learn.microsoft.com/en-us/sql/t-sql/language-reference                           |
| SQL Server CREATE TABLE           | https://learn.microsoft.com/en-us/sql/t-sql/statements/create-table-transact-sql         |
| SQL Server Data Types             | https://learn.microsoft.com/en-us/sql/t-sql/data-types/                                  |
| SQL Server Index Design Guide     | https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-index-design-guide |
| SQL Server Transactions           | https://learn.microsoft.com/en-us/sql/t-sql/language-elements/transactions-transact-sql  |
| Oracle SQL Language Reference     | https://docs.oracle.com/en/database/oracle/oracle-database/23/sqlrf/                     |
| Oracle CREATE TABLE               | https://docs.oracle.com/en/database/oracle/oracle-database/23/sqlrf/CREATE-TABLE.html    |
| OWASP SQL Injection Prevention    | https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html |
| OWASP Query Parameterization      | https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html   |
| Python sqlite3                    | https://docs.python.org/3/library/sqlite3.html                                           |
| Psycopg 3                         | https://www.psycopg.org/psycopg3/docs/                                                   |
| node-postgres                     | https://node-postgres.com/                                                               |
| SQLAlchemy                        | https://docs.sqlalchemy.org/                                                             |

### Additional Resources

| Resource                           | URL                                                       |
| ---------------------------------- | --------------------------------------------------------- |
| Bobby Tables (SQL Injection Guide) | https://bobby-tables.com/                                 |
| Use The Index, Luke                | https://use-the-index-luke.com/                           |
| PostgreSQL Wiki: Don't Do This     | https://wiki.postgresql.org/wiki/Don%27t_Do_This          |
| MySQL Best Practices               | https://dev.mysql.com/doc/refman/8.4/en/optimization.html |
| SQL Style Guide (Simon Holywell)   | https://www.sqlstyle.guide/                               |

---

## Appendix A: Quick Decision Trees

### A.1: SELECT query → what structure?

```
START
 │
 ├─ Simple single-table read? → SELECT explicit_cols FROM t WHERE ... LIMIT n
 │
 ├─ Two-table read with related data? → Use JOIN (INNER if mandatory, LEFT if optional)
 │
 ├─ Multi-step transformation? → Use CTE (WITH ... AS)
 │
 ├─ Need ranking or running total? → Use window functions
 │
 ├─ Hierarchical data? → Use recursive CTE
 │
 ├─ Check existence only? → SELECT EXISTS(...) or SELECT 1 ... LIMIT 1
 │
 ├─ Paginated results (small set)? → LIMIT + OFFSET
 │
 └─ Paginated results (large set / infinite scroll)? → Keyset/cursor pagination
```

### A.2: Performance problem → what to check?

```
START
 │
 ├─ Query is slow → EXPLAIN (ANALYZE, BUFFERS) first
 │   │
 │   ├─ Sequential scan on large table? → Add index on WHERE/JOIN columns
 │   │
 │   ├─ Index scan but slow? → Check if covering index needed, or query rewrites
 │   │
 │   ├─ Nested loop on large tables? → Check JOIN conditions and indexes
 │   │
 │   ├─ Sort spilling to disk? → Increase work_mem (PG) or add index for ORDER BY
 │   │
 │   └─ Hash join running out of memory? → Increase hash_mem_multiplier (PG 15+)
 │
 ├─ High write latency? → Check index count, fillfactor, WAL configuration
 │
 ├─ Lock contention? → Check isolation level, lock ordering, transaction duration
 │
 └─ High CPU? → Check for function calls in WHERE, complex expressions, frequent re-parsing
```

---

**End of SQL Development Paradigm Skill**

*Generated based on official documentation from PostgreSQL, MySQL, SQLite, SQL Server, Oracle, and OWASP. All conventions and examples reflect production engineering standards. Version-dependent features are noted where applicable.*
