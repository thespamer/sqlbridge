# SQLBridge - Guia de Início Rápido

## Instalação

```bash
pip install sqlbridge
```

## Uso Básico (5 minutos)

### 1. Importar e Conectar

```python
import sqlite3
from sqlbridge import SQLBridge

# Conecte com qualquer banco (exemplo com SQLite)
conn = sqlite3.connect('mydb.db')
bridge = SQLBridge(conn)  # Detecta automaticamente o banco
```

### 2. Criar Tabelas

```python
# Escreva SQL padrão simples
bridge.execute("""
    CREATE TABLE users (
        id INTEGER AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100),
        email VARCHAR(255) UNIQUE,
        is_active BOOLEAN DEFAULT TRUE
    )
""")
```

SQLBridge traduz automaticamente para o banco conectado:
- **MySQL**: `AUTO_INCREMENT`, `TINYINT(1)`
- **PostgreSQL**: `SERIAL`, `BOOLEAN`
- **Oracle**: `GENERATED AS IDENTITY`, `NUMBER(1)`
- **SQL Server**: `IDENTITY(1,1)`, `BIT`

### 3. Inserir Dados

```python
bridge.execute(
    "INSERT INTO users (name, email) VALUES (?, ?)",
    ('João Silva', 'joao@example.com')
)
```

### 4. Consultar Dados

```python
# Retornar todos os resultados
users = bridge.query("SELECT * FROM users WHERE is_active = 1")
for user in users:
    print(user)

# Retornar um único resultado
user = bridge.query_one("SELECT * FROM users WHERE email = ?", ('joao@example.com',))
```

### 5. Usar Context Manager

```python
with SQLBridge(conn) as bridge:
    bridge.execute("CREATE TABLE products (id INTEGER PRIMARY KEY)")
    products = bridge.query("SELECT * FROM products")
# Conexão fechada automaticamente
```

## Exemplos por Banco de Dados

### MySQL

```python
import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="password",
    database="mydb"
)

bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
```

### PostgreSQL

```python
import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="mydb",
    user="postgres",
    password="password"
)

bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Traduz para: id SERIAL PRIMARY KEY
```

### SQL Server

```python
import pyodbc

conn = pyodbc.connect(
    'DRIVER={ODBC Driver 17 for SQL Server};'
    'SERVER=localhost;'
    'DATABASE=mydb;'
    'UID=sa;'
    'PWD=password'
)

bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Traduz para: id INTEGER IDENTITY(1,1) PRIMARY KEY
```

### Oracle

```python
import oracledb

conn = oracledb.connect(
    user="system",
    password="password",
    dsn="localhost:1521/XEPDB1"
)

bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Traduz para: id NUMBER GENERATED AS IDENTITY PRIMARY KEY
```

### SQLite

```python
import sqlite3

conn = sqlite3.connect('mydb.db')
bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Traduz para: id INTEGER AUTOINCREMENT PRIMARY KEY
```

## Recursos Principais

### Tradução Automática de Tipos

| SQL Padrão | MySQL | PostgreSQL | Oracle | SQL Server |
|------------|-------|------------|--------|------------|
| `INTEGER AUTO_INCREMENT` | `INTEGER AUTO_INCREMENT` | `SERIAL` | `NUMBER GENERATED AS IDENTITY` | `INTEGER IDENTITY(1,1)` |
| `BOOLEAN` | `TINYINT(1)` | `BOOLEAN` | `NUMBER(1)` | `BIT` |
| `TEXT` | `TEXT` | `TEXT` | `CLOB` | `VARCHAR(MAX)` |
| `DATETIME` | `DATETIME` | `TIMESTAMP` | `TIMESTAMP` | `DATETIME2` |

### Tradução de LIMIT/OFFSET

```python
sql = "SELECT * FROM users ORDER BY id LIMIT 10 OFFSET 20"
```

- **MySQL/PostgreSQL/SQLite**: `LIMIT 10 OFFSET 20`
- **SQL Server/Oracle/DB2**: `OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY`
- **Informix**: `SKIP 20 FIRST 10`

### Tradução de Funções de Data

```python
sql = "SELECT DATE_ADD(created_at, INTERVAL 7 DAY) FROM orders"
```

- **MySQL**: `DATE_ADD(created_at, INTERVAL 7 DAY)`
- **PostgreSQL**: `created_at + INTERVAL '7 days'`
- **Oracle**: `created_at + INTERVAL '7' DAY`
- **SQL Server**: `DATEADD(day, 7, created_at)`
- **SQLite**: `datetime(created_at, '+7 days')`

### Concatenação de Strings

```python
sql = "SELECT CONCAT(first_name, ' ', last_name) FROM users"
```

- **MySQL**: `CONCAT(first_name, ' ', last_name)`
- **PostgreSQL/Oracle**: `first_name || ' ' || last_name`
- **SQL Server**: `first_name + ' ' + last_name`

## Modo Debug

```python
bridge = SQLBridge(conn, debug=True)
bridge.execute("SELECT * FROM users LIMIT 10")

# Saída:
# [SQLBridge] Dialeto detectado: postgresql
# [SQLBridge] Original SQL:
# SELECT * FROM users LIMIT 10
# [SQLBridge] Translated SQL:
# SELECT * FROM users LIMIT 10
```

## Scripts de Migração

```python
migration = """
    CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY);
    CREATE TABLE posts (id INTEGER AUTO_INCREMENT PRIMARY KEY);
    CREATE TABLE comments (id INTEGER AUTO_INCREMENT PRIMARY KEY);
"""

bridge.execute_script(migration)
```

## Próximos Passos

1. Veja exemplos completos em `/examples`
2. Execute os testes: `pytest tests/`
3. Leia a documentação completa no README.md

## Suporte

- **Issues**: https://github.com/thespamer/sqlbridge/issues
- **Documentação**: https://sqlbridge.readthedocs.io
- **Email**: contact@sqlbridge.dev

## Licença

MIT License - use livremente em projetos comerciais e open source!
