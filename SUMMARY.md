# SQLBridge - Resumo Executivo

## 🎯 O que é SQLBridge?

**SQLBridge** é uma biblioteca Python que permite escrever SQL padrão uma única vez e executá-lo em qualquer banco de dados, com tradução automática e transparente.

## ✨ Principais Diferenciais

### 1. **Simplicidade Extrema**
```python
# Escreva SQL padrão
bridge.execute("CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)")

# Funciona em MySQL, PostgreSQL, Oracle, SQL Server, DB2, Informix, SQLite
# Tradução automática para cada banco!
```

### 2. **Zero Configuração**
```python
import psycopg2
from sqlbridge import SQLBridge

conn = psycopg2.connect(...)
bridge = SQLBridge(conn)  # Detecta automaticamente PostgreSQL!
```

### 3. **Zero Dependências**
- Apenas Python padrão
- Sem bibliotecas externas
- Leve e rápido

### 4. **CLI Poderoso**
```bash
# Traduzir scripts SQL via linha de comando
sqlbridge translate -i mysql_schema.sql -o postgres_schema.sql -t postgresql
```

## 📊 Comparação Rápida

| Característica | SQLBridge | SQLAlchemy | PyDAL |
|----------------|-----------|------------|-------|
| SQL Nativo | ✅ | ❌ | ❌ |
| Curva de Aprendizado | Baixa | Alta | Média |
| Dependências | Zero | Várias | Várias |
| CLI | ✅ | ❌ | ❌ |
| ORM | ❌ | ✅ | ✅ |
| Tradução Automática | ✅ | ❌ | ❌ |

## 🚀 Features Implementadas

### ✅ Core (v1.0.0)
- [x] 7 bancos de dados suportados
- [x] Tradução automática de tipos
- [x] AUTO_INCREMENT para cada banco
- [x] LIMIT/OFFSET
- [x] Funções de data
- [x] Concatenação de strings
- [x] Detecção automática de dialeto
- [x] API Python completa
- [x] Testes unitários (>90% cobertura)

### ✅ Avançado (v1.1.0)
- [x] CTEs (Common Table Expressions)
- [x] CTEs recursivos
- [x] Window Functions completas
- [x] CLI para tradução de scripts
- [x] Modo debug
- [x] Context manager
- [x] Documentação completa

## 📦 Estrutura do Projeto

```
sqlbridge/
├── sqlbridge/              # Código fonte
│   ├── __init__.py        # API pública
│   ├── core.py            # Classe SQLBridge
│   ├── detector.py        # Detecção de dialeto
│   ├── cli.py             # Interface CLI
│   └── dialects/          # Dialetos SQL
│       ├── base.py        # Classe base
│       ├── mysql.py       # MySQL/MariaDB
│       ├── postgresql.py  # PostgreSQL
│       ├── oracle.py      # Oracle
│       ├── sqlserver.py   # SQL Server
│       ├── db2.py         # IBM DB2
│       ├── informix.py    # IBM Informix
│       └── sqlite.py      # SQLite
├── tests/                 # Testes unitários
│   ├── test_core.py
│   ├── test_dialects.py
│   └── test_cte_window.py
├── examples/              # Exemplos práticos
│   ├── basic_usage.py
│   ├── advanced_usage.py
│   ├── multi_database.py
│   └── cte_and_window_functions.py
├── README.md              # Documentação principal
├── QUICKSTART.md          # Guia rápido
├── CLI.md                 # Guia do CLI
├── FEATURES.md            # Lista de features
└── CONTRIBUTING.md        # Guia de contribuição
```

## 💡 Casos de Uso

### 1. Migração de Banco de Dados
```bash
# Converter schema MySQL para PostgreSQL
sqlbridge translate -i mysql_dump.sql -o postgres_schema.sql -t postgresql
```

### 2. Desenvolvimento Multi-Banco
```python
# Mesmo código funciona em qualquer banco
def create_schema(connection):
    bridge = SQLBridge(connection)
    bridge.execute("""
        CREATE TABLE users (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            is_active BOOLEAN DEFAULT TRUE
        )
    """)
```

### 3. CI/CD Pipeline
```yaml
# GitHub Actions
- name: Generate DB Schemas
  run: |
    sqlbridge translate -i schema.sql -o mysql.sql -t mysql
    sqlbridge translate -i schema.sql -o postgres.sql -t postgresql
```

### 4. Prototipagem Rápida
```python
# Desenvolva com SQLite, deploy em PostgreSQL
# Sem mudar uma linha de código!
```

## 📈 Estatísticas

- **Linhas de código**: ~3,500
- **Testes**: 50+
- **Cobertura**: >90%
- **Dialetos**: 7
- **Traduções**: 50+
- **Dependências**: 0
- **Licença**: MIT

## 🎓 Quando Usar SQLBridge?

### ✅ Use SQLBridge quando:
- Precisa suportar múltiplos bancos de dados
- Quer escrever SQL nativo, não aprender ORM
- Precisa migrar entre bancos
- Quer uma solução leve e rápida
- Precisa de CLI para scripts
- Desenvolvimento multi-banco

### ❌ Não use SQLBridge quando:
- Precisa de ORM completo → Use SQLAlchemy
- Aplicação específica para um único banco
- Precisa de migrations complexas → Use Alembic
- Precisa de stored procedures complexas (ainda em dev)

## 🚀 Início Rápido (30 segundos)

```bash
# 1. Instalar
pip install sqlbridge

# 2. Usar
python -c "
from sqlbridge import SQLBridge
import sqlite3

conn = sqlite3.connect(':memory:')
bridge = SQLBridge(conn)

bridge.execute('''
    CREATE TABLE users (
        id INTEGER AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100)
    )
''')

print('✅ Tabela criada com sucesso!')
"
```

## 📚 Documentação

| Documento | Descrição | Tempo de Leitura |
|-----------|-----------|------------------|
| [README.md](README.md) | Documentação principal | 10 min |
| [QUICKSTART.md](QUICKSTART.md) | Guia de início rápido | 5 min |
| [CLI.md](CLI.md) | Guia completo do CLI | 15 min |
| [FEATURES.md](FEATURES.md) | Lista de features | 5 min |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Como contribuir | 10 min |

## 🎯 Roadmap

### ✅ Concluído (v1.1.0)
- Suporte a 7 bancos
- CTEs e Window Functions
- CLI completo

### 🚧 Próximos (v1.2.0)
- Stored procedures
- Plugin VS Code
- Views materializadas

### 🔮 Futuro (v2.0.0)
- Query builder fluente
- Schema migrations
- ORM leve opcional

## 🤝 Contribua!

SQLBridge é open source (MIT License). Contribuições são muito bem-vindas!

```bash
# Fork, clone e contribua
git clone https://github.com/thespamer/sqlbridge.git
cd sqlbridge
pip install -e ".[dev]"
pytest tests/
```

## 📞 Suporte

- **GitHub**: https://github.com/thespamer/sqlbridge
- **Issues**: https://github.com/thespamer/sqlbridge/issues
- **Email**: contact@sqlbridge.dev
- **Docs**: https://sqlbridge.readthedocs.io

## ⭐ Mostre seu Apoio

Se você gostou do SQLBridge, dê uma ⭐ no GitHub!

---

**SQLBridge - Escreva SQL uma vez, execute em qualquer lugar! 🌉**
