# Query Parameterization — Key Extract from OWASP

Source: https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html

## Core Principle

"Parameterized queries are the primary defense against SQL injection."
Client-side parameterization is NOT enough — must be server-side.

## Language-Specific Examples

### Python sqlite3

```python
cursor.execute(
    "SELECT id, email, created_at FROM users WHERE email = ?",
    (email,)
)
```

### Psycopg (PostgreSQL)

```python
cursor.execute(
    "SELECT id, email, created_at FROM users WHERE email = %s",
    (email,)
)
```

### node-postgres

```javascript
const result = await client.query(
    'SELECT id, email, created_at FROM users WHERE email = $1',
    [email]
);
```

### SQLAlchemy Core

```python
from sqlalchemy import text
result = connection.execute(
    text("SELECT id, email FROM users WHERE email = :email"),
    {"email": email}
)
```

### PHP PDO

```php
$stmt = $dbh->prepare("INSERT INTO REGISTRY (name, value) VALUES (:name, :value)");
$stmt->bindParam(':name', $name);
$stmt->bindParam(':value', $value);
```

### Ruby ActiveRecord

```ruby
Project.where("name = :name", name: name)
```

### Java JDBC

```java
PreparedStatement pstmt = connection.prepareStatement(
    "SELECT * FROM users WHERE email = ?"
);
pstmt.setString(1, email);
```

### Rust SQLx

```rust
sqlx::query_as!(User, "SELECT * FROM users WHERE email = ?", email)
```

## Stored Procedure Warnings

- Oracle: Use `EXECUTE IMMEDIATE` with `:1, :2` placeholders
- SQL Server: Use `sp_executesql` with declared parameters
- Both MUST NOT concatenate user input into dynamic SQL strings
