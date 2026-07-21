# SQL Injection Prevention — Key Extract from OWASP

Source: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html

## Primary Defenses (in order of preference)

### Defense 1: Prepared Statements (Parameterized Queries)

The first line of defense. Forces the developer to define all SQL code first, then pass parameters separately — the database always distinguishes between code and data.

### Defense 2: Stored Procedures

Conditionally safe — but only if parameters are bound properly. Risk: "dynamically constructing SQL inside stored procedures can introduce injection."

### Defense 3: Allow-list Input Validation

For non-bindable parts of queries (table names, column names, sort order). Map user input to legal/expected values via switches or maps.

### Defense 4: Escaping User Input

STRONGLY DISCOURAGED. "This approach is very database specific... we CANNOT guarantee that this option will prevent all SQL injection in all situations."

## Defense in Depth

- **Least Privilege**: Minimize privileges for every database account. Different accounts for different application functions.
- **Views**: Restrict access to specific fields via SQL views.
- **Allow-list Validation**: Also a secondary defense everywhere else.

## Code Examples (safe patterns)

### Java JDBC PreparedStatement

```java
String query = "SELECT account_balance FROM user_data WHERE user_name = ?";
PreparedStatement pstmt = connection.prepareStatement(query);
pstmt.setString(1, custname);
ResultSet results = pstmt.executeQuery();
```

### Hibernate HQL (Named Parameters)

```java
Query safeHQLQuery = session.createQuery("from Inventory where productID=:productid");
safeHQLQuery.setParameter("productid", userSuppliedParameter);
```

### C# .NET

```csharp
String query = "SELECT account_balance FROM user_data WHERE user_name = ?";
OleDbCommand command = new OleDbCommand(query, connection);
command.Parameters.Add(new OleDbParameter("customerName", CustomerName Name.Text));
```
