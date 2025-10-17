# SQLBridge CLI - Guia Completo

## Instalação

Após instalar o SQLBridge, o comando `sqlbridge` estará disponível:

```bash
pip install sqlbridge
```

## Comandos Disponíveis

### `sqlbridge translate` - Traduzir SQL

Traduz scripts SQL de um dialeto para outro.

#### Sintaxe

```bash
sqlbridge translate [opções]
```

#### Opções

- `-i, --input FILE` - Arquivo SQL de entrada (omita para ler do stdin)
- `-o, --output FILE` - Arquivo SQL de saída (omita para imprimir no stdout)
- `-s, --source DIALECT` - Dialeto de origem (padrão: standard)
- `-t, --target DIALECT` - Dialeto de destino (obrigatório)
- `-v, --verbose` - Modo verbose (mostra progresso)

#### Dialetos Suportados

- `mysql` - MySQL / MariaDB
- `postgresql` (ou `postgres`) - PostgreSQL
- `oracle` - Oracle Database
- `sqlserver` (ou `mssql`) - Microsoft SQL Server
- `db2` - IBM DB2
- `informix` - IBM Informix
- `sqlite` - SQLite

#### Exemplos

**1. Traduzir arquivo para PostgreSQL:**
```bash
sqlbridge translate -i schema.sql -o schema_pg.sql -t postgresql
```

**2. Traduzir e imprimir no terminal:**
```bash
sqlbridge translate -i migration.sql -t mysql
```

**3. Traduzir do stdin:**
```bash
echo "SELECT * FROM users LIMIT 10" | sqlbridge translate -t oracle
```

**4. Modo verbose:**
```bash
sqlbridge translate -i large_script.sql -o output.sql -t sqlserver -v
```
Saída:
```
📖 Lendo arquivo: large_script.sql
🔄 Traduzindo de standard para sqlserver...
✅ Arquivo traduzido salvo em: output.sql
```

**5. Pipeline com outros comandos:**
```bash
# Converter e aplicar diretamente no banco
sqlbridge translate -i mysql_dump.sql -t postgresql | psql -U user -d database

# Converter múltiplos arquivos
for file in *.sql; do
    sqlbridge translate -i "$file" -o "pg_$file" -t postgresql
done
```

**6. Comparar traduções:**
```bash
# Gerar versões para diferentes bancos
sqlbridge translate -i app_schema.sql -t mysql > mysql_schema.sql
sqlbridge translate -i app_schema.sql -t postgresql > pg_schema.sql
sqlbridge translate -i app_schema.sql -t oracle > oracle_schema.sql

# Comparar diferenças
diff mysql_schema.sql pg_schema.sql
```

### `sqlbridge list` - Listar Dialetos

Lista todos os dialetos SQL suportados.

#### Sintaxe

```bash
sqlbridge list
```

#### Exemplo

```bash
$ sqlbridge list
🗄️  Dialetos SQL Suportados:

  • db2          - IBM DB2
  • informix     - IBM Informix
  • mysql        - MySQL / MariaDB
  • oracle       - Oracle Database
  • postgresql   - PostgreSQL
  • sqlite       - SQLite
  • sqlserver    - Microsoft SQL Server
```

### `sqlbridge examples` - Ver Exemplos

Mostra exemplos de uso do CLI.

#### Sintaxe

```bash
sqlbridge examples
```

#### Exemplo

```bash
$ sqlbridge examples
📚 Exemplos de Uso do SQLBridge CLI

1. Traduzir arquivo SQL:
   sqlbridge translate -i script.sql -o output.sql -t postgresql

2. Traduzir e imprimir no terminal:
   sqlbridge translate -i script.sql -t mysql

3. Traduzir do stdin:
   echo "SELECT * FROM users LIMIT 10" | sqlbridge translate -t oracle

...
```

## Casos de Uso Comuns

### 1. Migração de Banco de Dados

Converter schema de MySQL para PostgreSQL:

```bash
# Exportar schema MySQL
mysqldump -u root -p --no-data mydb > mysql_schema.sql

# Converter para PostgreSQL
sqlbridge translate -i mysql_schema.sql -o pg_schema.sql -t postgresql

# Aplicar no PostgreSQL
psql -U postgres -d mydb -f pg_schema.sql
```

### 2. Desenvolvimento Multi-Banco

Manter um schema padrão e gerar versões para cada banco:

```bash
#!/bin/bash
# deploy_schema.sh

SCHEMA="app_schema.sql"

# Gerar para cada banco
sqlbridge translate -i $SCHEMA -o mysql_schema.sql -t mysql
sqlbridge translate -i $SCHEMA -o pg_schema.sql -t postgresql
sqlbridge translate -i $SCHEMA -o oracle_schema.sql -t oracle
sqlbridge translate -i $SCHEMA -o mssql_schema.sql -t sqlserver

echo "✅ Schemas gerados para todos os bancos!"
```

### 3. Testes de Compatibilidade

Verificar como SQL será traduzido antes de executar:

```bash
# Ver tradução sem executar
sqlbridge translate -i query.sql -t postgresql

# Comparar com original
diff query.sql <(sqlbridge translate -i query.sql -t postgresql)
```

### 4. CI/CD Pipeline

Integrar no pipeline de deploy:

```yaml
# .github/workflows/deploy.yml
- name: Traduzir Schema
  run: |
    sqlbridge translate -i schema.sql -o deploy_schema.sql -t ${{ matrix.database }}
    
- name: Deploy Schema
  run: |
    # Aplicar schema traduzido
    ./deploy_to_${{ matrix.database }}.sh deploy_schema.sql
```

### 5. Documentação

Gerar exemplos de SQL para diferentes bancos na documentação:

```bash
# Gerar exemplos
sqlbridge translate -i example.sql -t mysql > docs/mysql_example.sql
sqlbridge translate -i example.sql -t postgresql > docs/pg_example.sql
sqlbridge translate -i example.sql -t oracle > docs/oracle_example.sql
```

## Tratamento de Erros

### Arquivo não encontrado

```bash
$ sqlbridge translate -i nonexistent.sql -t mysql
❌ Erro: Arquivo 'nonexistent.sql' não encontrado.
```

### Dialeto inválido

```bash
$ sqlbridge translate -i script.sql -t invalid_db
❌ Erro: Dialeto 'invalid_db' não suportado. Dialetos disponíveis: mysql, postgresql, oracle, sqlserver, db2, informix, sqlite
```

## Dicas e Truques

### 1. Usar com Git Hooks

Pre-commit hook para validar SQL:

```bash
#!/bin/bash
# .git/hooks/pre-commit

for file in $(git diff --cached --name-only | grep '.sql$'); do
    echo "Validando $file..."
    sqlbridge translate -i "$file" -t postgresql > /dev/null
    if [ $? -ne 0 ]; then
        echo "❌ Erro ao traduzir $file"
        exit 1
    fi
done
```

### 2. Criar Aliases

```bash
# ~/.bashrc ou ~/.zshrc
alias sql2mysql='sqlbridge translate -t mysql'
alias sql2pg='sqlbridge translate -t postgresql'
alias sql2oracle='sqlbridge translate -t oracle'

# Uso:
cat script.sql | sql2pg
```

### 3. Integrar com Editores

**VS Code Task:**

```json
{
    "label": "Traduzir SQL para PostgreSQL",
    "type": "shell",
    "command": "sqlbridge translate -i ${file} -t postgresql",
    "group": "build"
}
```

**Vim:**

```vim
" Traduzir buffer atual para PostgreSQL
:!sqlbridge translate -t postgresql < %
```

## Performance

O CLI é otimizado para processar arquivos grandes:

- **Arquivos pequenos** (< 1MB): Instantâneo
- **Arquivos médios** (1-10MB): < 1 segundo
- **Arquivos grandes** (10-100MB): 1-5 segundos
- **Arquivos muito grandes** (> 100MB): Considere dividir em partes

## Limitações

1. **Stored Procedures**: Tradução limitada (em desenvolvimento)
2. **Sintaxe proprietária**: Recursos específicos de cada banco podem não ser traduzidos
3. **Comentários**: Preservados, mas não traduzidos
4. **Encoding**: Assume UTF-8 por padrão

## Suporte

- **Issues**: https://github.com/thespamer/sqlbridge/issues
- **Documentação**: https://sqlbridge.readthedocs.io
- **Email**: contact@sqlbridge.dev

## Contribuindo

Quer adicionar novos recursos ao CLI? Veja [CONTRIBUTING.md](CONTRIBUTING.md)!
