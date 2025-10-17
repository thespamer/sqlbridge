# SQLBridge 🌉

**A biblioteca Python mais simples e transparente para abstração SQL multi-banco de dados.**

[English](README.md) | **Português**

## 🎯 Por que SQLBridge?

Diferente de ORMs pesados como SQLAlchemy, SQLBridge permite que você escreva SQL padrão simples e ele traduz automaticamente para qualquer banco de dados suportado.

### Vantagens

- ✅ **SQL Nativo**: Escreva SQL padrão, sem aprender nova sintaxe
- ✅ **Zero Configuração**: Detecta automaticamente o banco conectado
- ✅ **Transparente**: Funciona com qualquer driver DB-API 2.0
- ✅ **Leve**: Sem overhead de ORM, zero dependências externas
- ✅ **Inteligente**: Traduz tipos, funções e sintaxes automaticamente
- ✅ **CLI Poderoso**: Traduza scripts SQL via linha de comando
- ✅ **SQL Avançado**: Suporte a CTEs e Window Functions

### Bancos Suportados

✅ MySQL / MariaDB  
✅ PostgreSQL  
✅ Oracle Database  
✅ Microsoft SQL Server  
✅ IBM DB2  
✅ IBM Informix  
✅ SQLite  

## 🚀 Instalação

```bash
pip install sqlbridge
```

## 📖 Início Rápido

### Uso Básico

```python
from sqlbridge import SQLBridge
import psycopg2

# Conecte com qualquer banco
conn = psycopg2.connect("postgresql://localhost/mydb")
bridge = SQLBridge(conn)  # Detecta automaticamente PostgreSQL

# Escreva SQL padrão simples
sql = """
    CREATE TABLE users (
        id INTEGER AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(255) UNIQUE,
        is_active BOOLEAN DEFAULT TRUE,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
"""

# SQLBridge traduz automaticamente para PostgreSQL
bridge.execute(sql)

# Resultado traduzido:
# CREATE TABLE users (
#     id SERIAL PRIMARY KEY,
#     name VARCHAR(100) NOT NULL,
#     email VARCHAR(255) UNIQUE,
#     is_active BOOLEAN DEFAULT TRUE,
#     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
# )
```

### CLI - Linha de Comando

```bash
# Traduzir arquivo SQL
sqlbridge translate -i mysql_schema.sql -o postgres_schema.sql -t postgresql

# Ver tradução no terminal
sqlbridge translate -i script.sql -t oracle

# Usar em pipelines
cat migration.sql | sqlbridge translate -t sqlserver > output.sql

# Listar dialetos suportados
sqlbridge list
```

## 🔥 Exemplos Avançados

### CTEs (Common Table Expressions)

```python
# SQL padrão com CTE - funciona em todos os bancos modernos
sql = """
    WITH dept_avg AS (
        SELECT department, AVG(salary) as avg_salary
        FROM employees
        GROUP BY department
    )
    SELECT e.name, e.salary, d.avg_salary
    FROM employees e
    JOIN dept_avg d ON e.department = d.department
    WHERE e.salary > d.avg_salary
"""

bridge.execute(sql)
```

### Window Functions

```python
# SQL padrão com Window Functions
sql = """
    SELECT 
        name,
        salary,
        department,
        ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) as rank,
        AVG(salary) OVER (PARTITION BY department) as dept_avg,
        LAG(salary) OVER (ORDER BY hire_date) as prev_salary
    FROM employees
"""

results = bridge.query(sql)
```

### Tradução Automática

```python
# O mesmo SQL funciona em qualquer banco!

# MySQL
conn = mysql.connector.connect(...)
bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Resultado: id INTEGER AUTO_INCREMENT PRIMARY KEY

# PostgreSQL
conn = psycopg2.connect(...)
bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Resultado: id SERIAL PRIMARY KEY

# SQL Server
conn = pyodbc.connect(...)
bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Resultado: id INTEGER IDENTITY(1,1) PRIMARY KEY

# Oracle
conn = oracledb.connect(...)
bridge = SQLBridge(conn)
bridge.execute("CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)")
# Resultado: id NUMBER GENERATED AS IDENTITY PRIMARY KEY
```

## 🛠️ API Completa

### Métodos Principais

```python
# Executar SQL traduzido
bridge.execute(sql, params=None)

# Consultar e retornar resultados
results = bridge.query(sql, params=None)

# Retornar um único resultado
result = bridge.query_one(sql, params=None)

# Traduzir sem executar
translated = bridge.translate(sql)

# Executar múltiplos statements
bridge.execute_many([sql1, sql2, sql3])

# Executar script completo
bridge.execute_script("""
    CREATE TABLE users (...);
    CREATE TABLE posts (...);
    INSERT INTO users VALUES (...);
""")
```

### Context Manager

```python
with SQLBridge(conn) as bridge:
    bridge.execute("CREATE TABLE test (id INTEGER PRIMARY KEY)")
    results = bridge.query("SELECT * FROM test")
# Conexão fechada automaticamente
```

### Modo Debug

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

## 📊 Traduções Suportadas

### Tipos de Dados

| SQL Padrão | MySQL | PostgreSQL | Oracle | SQL Server |
|------------|-------|------------|--------|------------|
| `INTEGER AUTO_INCREMENT` | `INTEGER AUTO_INCREMENT` | `SERIAL` | `NUMBER GENERATED AS IDENTITY` | `INTEGER IDENTITY(1,1)` |
| `BOOLEAN` | `TINYINT(1)` | `BOOLEAN` | `NUMBER(1)` | `BIT` |
| `TEXT` | `TEXT` | `TEXT` | `CLOB` | `VARCHAR(MAX)` |
| `DATETIME` | `DATETIME` | `TIMESTAMP` | `TIMESTAMP` | `DATETIME2` |

### LIMIT/OFFSET

```sql
-- SQL Padrão
SELECT * FROM users ORDER BY id LIMIT 10 OFFSET 20

-- MySQL/PostgreSQL/SQLite
SELECT * FROM users ORDER BY id LIMIT 10 OFFSET 20

-- SQL Server/Oracle/DB2
SELECT * FROM users ORDER BY id OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY

-- Informix
SELECT SKIP 20 FIRST 10 * FROM users ORDER BY id
```

### Funções de Data

```sql
-- SQL Padrão
SELECT DATE_ADD(created_at, INTERVAL 7 DAY) FROM orders

-- MySQL
SELECT DATE_ADD(created_at, INTERVAL 7 DAY) FROM orders

-- PostgreSQL
SELECT created_at + INTERVAL '7 days' FROM orders

-- SQL Server
SELECT DATEADD(day, 7, created_at) FROM orders

-- Oracle
SELECT created_at + INTERVAL '7' DAY FROM orders

-- SQLite
SELECT datetime(created_at, '+7 days') FROM orders
```

### Concatenação de Strings

```sql
-- SQL Padrão
SELECT CONCAT(first_name, ' ', last_name) FROM users

-- MySQL
SELECT CONCAT(first_name, ' ', last_name) FROM users

-- PostgreSQL/Oracle
SELECT first_name || ' ' || last_name FROM users

-- SQL Server
SELECT first_name + ' ' + last_name FROM users
```

## 🖥️ CLI - Exemplos Práticos

### Migração de Banco

```bash
# Exportar schema MySQL
mysqldump -u root -p --no-data mydb > mysql_schema.sql

# Converter para PostgreSQL
sqlbridge translate -i mysql_schema.sql -o pg_schema.sql -t postgresql

# Aplicar no PostgreSQL
psql -U postgres -d mydb -f pg_schema.sql
```

### CI/CD Pipeline

```bash
# Script de deploy multi-banco
#!/bin/bash

SCHEMA="app_schema.sql"

# Gerar para cada banco
sqlbridge translate -i $SCHEMA -o mysql_schema.sql -t mysql
sqlbridge translate -i $SCHEMA -o pg_schema.sql -t postgresql
sqlbridge translate -i $SCHEMA -o oracle_schema.sql -t oracle

echo "✅ Schemas gerados para todos os bancos!"
```

### Comparar Traduções

```bash
# Gerar versões
sqlbridge translate -i script.sql -t mysql > mysql.sql
sqlbridge translate -i script.sql -t postgresql > pg.sql

# Ver diferenças
diff mysql.sql pg.sql
```

## 📋 Roadmap

- [x] Suporte básico para 7 bancos de dados
- [x] Tradução de tipos de dados
- [x] Tradução de funções comuns
- [x] Suporte a CTEs (Common Table Expressions)
- [x] Suporte a Window Functions
- [x] CLI para tradução de scripts SQL
- [ ] Tradução de stored procedures
- [ ] Plugin para VS Code
- [ ] Query builder fluente
- [ ] Schema migrations automáticas

## 🧪 Testes

```bash
# Instalar dependências de desenvolvimento
pip install -e ".[dev]"

# Rodar testes
pytest tests/

# Com cobertura
pytest --cov=sqlbridge tests/

# Testes específicos
pytest tests/test_dialects.py -v
```

## 📚 Documentação

- **[QUICKSTART.md](QUICKSTART.md)** - Guia de início rápido (5 minutos)
- **[CLI.md](CLI.md)** - Guia completo do CLI
- **[FEATURES.md](FEATURES.md)** - Lista completa de features
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Como contribuir
- **[CHANGELOG.md](CHANGELOG.md)** - Histórico de versões
- **[examples/](examples/)** - Exemplos práticos

## 🤝 Contribuindo

Contribuições são muito bem-vindas! 

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

Veja [CONTRIBUTING.md](CONTRIBUTING.md) para mais detalhes.

## 📄 Licença

MIT License - use livremente em projetos comerciais e open source!

Veja [LICENSE](LICENSE) para detalhes.

## 🙏 Agradecimentos

Inspirado por SQLAlchemy, mas focado em simplicidade e transparência.

## 📞 Suporte

- **Issues**: https://github.com/thespamer/sqlbridge/issues
- **Documentação**: https://sqlbridge.readthedocs.io
- **Email**: contact@sqlbridge.dev

## ⭐ Mostre seu Apoio

Se você gostou do SQLBridge, dê uma ⭐ no GitHub!

---

**Criado com ❤️ para simplificar o desenvolvimento multi-banco de dados.**
