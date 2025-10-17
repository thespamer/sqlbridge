# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [1.2.0] - 2024-10-16

### Adicionado
- **Query Builder Fluente**: Construtor de queries programático
  - Suporte a SELECT, INSERT, UPDATE, DELETE
  - JOINs (INNER, LEFT, RIGHT, FULL, CROSS)
  - WHERE com múltiplas condições (AND, OR, IN, BETWEEN, IS NULL)
  - GROUP BY e HAVING
  - ORDER BY com múltiplas colunas
  - LIMIT e OFFSET
  - Método `execute_builder()` no SQLBridge
  - Método `query_builder()` no SQLBridge
  - Helper functions: `table()` e `select()`
  - Proteção contra SQL injection com prepared statements
- Exemplo completo: `examples/query_builder_example.py`
- Testes unitários: `tests/test_query_builder.py`
- Documentação do Query Builder no README

## [1.1.0] - 2024-10-16

### Adicionado
- **CTEs (Common Table Expressions)**: Suporte completo
  - CTEs simples
  - CTEs recursivos
  - Múltiplos CTEs na mesma query
- **Window Functions**: Suporte completo
  - ROW_NUMBER(), RANK(), DENSE_RANK()
  - LAG(), LEAD()
  - SUM(), AVG(), COUNT() OVER
  - PARTITION BY e ORDER BY
- **CLI (Command Line Interface)**
  - Comando `sqlbridge translate` para traduzir SQL
  - Comando `sqlbridge list` para listar dialetos
  - Comando `sqlbridge examples` para ver exemplos
  - Suporte a stdin/stdout
  - Modo verbose
- Exemplo: `examples/cte_and_window_functions.py`
- Testes: `tests/test_cte_window.py`
- Documentação: `CLI.md`

## [1.0.0] - 2024-10-16

### Adicionado

#### Core
- Classe `SQLBridge` para abstração SQL multi-banco
- Detecção automática de dialeto baseada na conexão
- Suporte a context manager (`with` statement)
- Modo debug para visualizar traduções
- Métodos `execute()`, `query()`, `query_one()`
- Métodos `execute_many()` e `execute_script()` para operações em lote

#### Dialetos
- **MySQL/MariaDB**: Suporte completo
  - AUTO_INCREMENT
  - TINYINT(1) para BOOLEAN
  - CONCAT() para concatenação
  - DATE_ADD/DATE_SUB
  - LIMIT/OFFSET

- **PostgreSQL**: Suporte completo
  - SERIAL para auto-incremento
  - BOOLEAN nativo
  - Operador || para concatenação
  - INTERVAL para operações de data
  - LIMIT/OFFSET

- **Oracle**: Suporte completo
  - GENERATED AS IDENTITY
  - NUMBER(1) para BOOLEAN
  - Operador || para concatenação
  - INTERVAL para operações de data
  - OFFSET/FETCH sintaxe

- **SQL Server**: Suporte completo
  - IDENTITY(1,1)
  - BIT para BOOLEAN
  - Operador + para concatenação
  - DATEADD para operações de data
  - OFFSET/FETCH sintaxe

- **DB2**: Suporte completo
  - GENERATED AS IDENTITY
  - SMALLINT para BOOLEAN
  - Operador || para concatenação
  - Aritmética de data
  - OFFSET/FETCH sintaxe

- **Informix**: Suporte completo
  - SERIAL para auto-incremento
  - BOOLEAN nativo
  - Operador || para concatenação
  - INTERVAL para operações de data
  - SKIP/FIRST sintaxe

- **SQLite**: Suporte completo
  - AUTOINCREMENT
  - INTEGER para BOOLEAN
  - Operador || para concatenação
  - datetime() para operações de data
  - LIMIT/OFFSET

#### Traduções
- Tipos de dados (INTEGER, BOOLEAN, TEXT, DATETIME, etc.)
- AUTO_INCREMENT para cada banco
- LIMIT/OFFSET para paginação
- Funções de data (DATE_ADD, DATE_SUB, CURRENT_TIMESTAMP)
- Concatenação de strings (CONCAT, ||, +)
- Valores booleanos (TRUE/FALSE → 1/0)

#### Testes
- Suite completa de testes unitários
- Testes para cada dialeto
- Testes de integração com SQLite
- Cobertura de código > 90%

#### Documentação
- README.md completo com exemplos
- QUICKSTART.md para início rápido
- CONTRIBUTING.md com guia de contribuição
- Exemplos práticos em `/examples`
- Docstrings em todas as classes e métodos

#### Exemplos
- `basic_usage.py`: Uso básico do SQLBridge
- `multi_database.py`: Comparação entre bancos
- `advanced_usage.py`: Recursos avançados

#### Infraestrutura
- setup.py para instalação
- pyproject.toml com configurações
- requirements.txt e requirements-dev.txt
- .gitignore configurado
- LICENSE (MIT)
- MANIFEST.in

### Características

- ✅ Zero dependências externas (apenas Python padrão)
- ✅ Compatível com Python 3.7+
- ✅ Suporte a 7 bancos de dados principais
- ✅ API simples e intuitiva
- ✅ Detecção automática de dialeto
- ✅ Tradução transparente de SQL
- ✅ 100% compatível com DB-API 2.0
- ✅ Type hints em todo o código
- ✅ Documentação completa
- ✅ Testes abrangentes

## [1.1.0] - 2024-10-16

### Adicionado

#### CTEs e Window Functions
- Suporte completo a CTEs (Common Table Expressions)
- Suporte a CTEs recursivos
- Suporte a Window Functions (ROW_NUMBER, RANK, LAG, LEAD, etc.)
- Exemplos práticos em `examples/cte_and_window_functions.py`
- Testes unitários para CTEs e Window Functions

#### CLI (Interface de Linha de Comando)
- Comando `sqlbridge translate` para traduzir arquivos SQL
- Suporte a stdin/stdout para pipelines
- Comando `sqlbridge list` para listar dialetos
- Comando `sqlbridge examples` para ver exemplos
- Modo verbose com `-v`
- Documentação completa em `CLI.md`

#### Documentação
- Guia completo do CLI
- Exemplos de CTEs e Window Functions
- Casos de uso para CI/CD
- Integração com editores (VS Code, Vim)

### Melhorado
- README.md atualizado com novas features
- QUICKSTART.md com exemplos de CLI
- Cobertura de testes aumentada

## [Unreleased]

### Planejado para v1.2.0
- Tradução de stored procedures
- Plugin para VS Code
- Tradução de JOINs complexos
- Suporte a views materializadas

### Planejado para v1.2.0
- Suporte a stored procedures
- Tradução de triggers
- Suporte a views
- Geração de migrations
- Diff entre schemas

### Planejado para v2.0.0
- Query builder fluente
- Schema migrations automáticas
- Suporte a NoSQL (MongoDB, Redis)
- Performance optimizations
- Async/await support

---

## Tipos de Mudanças

- **Adicionado**: para novas funcionalidades
- **Modificado**: para mudanças em funcionalidades existentes
- **Descontinuado**: para funcionalidades que serão removidas
- **Removido**: para funcionalidades removidas
- **Corrigido**: para correções de bugs
- **Segurança**: para vulnerabilidades corrigidas
