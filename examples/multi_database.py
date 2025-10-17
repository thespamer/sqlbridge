"""
Exemplo demonstrando tradução do mesmo SQL para múltiplos bancos.
"""

from sqlbridge.dialects import (
    MySQLDialect,
    PostgreSQLDialect,
    OracleDialect,
    SQLServerDialect,
    DB2Dialect,
    InformixDialect,
    SQLiteDialect,
)


def print_section(title):
    """Imprime seção formatada."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def demonstrate_create_table():
    """Demonstra tradução de CREATE TABLE."""
    print_section("CREATE TABLE - Tradução Multi-Banco")
    
    sql = """
        CREATE TABLE users (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(255) UNIQUE,
            is_active BOOLEAN DEFAULT TRUE,
            bio TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """
    
    print("\n📝 SQL Padrão:")
    print(sql)
    
    dialects = {
        'MySQL': MySQLDialect(),
        'PostgreSQL': PostgreSQLDialect(),
        'Oracle': OracleDialect(),
        'SQL Server': SQLServerDialect(),
        'DB2': DB2Dialect(),
        'Informix': InformixDialect(),
        'SQLite': SQLiteDialect(),
    }
    
    for name, dialect in dialects.items():
        print(f"\n🔹 {name}:")
        translated = dialect.translate(sql)
        print(translated)


def demonstrate_limit_offset():
    """Demonstra tradução de LIMIT/OFFSET."""
    print_section("LIMIT/OFFSET - Tradução Multi-Banco")
    
    sql = "SELECT * FROM users ORDER BY id LIMIT 10 OFFSET 20"
    
    print("\n📝 SQL Padrão:")
    print(sql)
    
    dialects = {
        'MySQL': MySQLDialect(),
        'PostgreSQL': PostgreSQLDialect(),
        'Oracle': OracleDialect(),
        'SQL Server': SQLServerDialect(),
        'DB2': DB2Dialect(),
        'Informix': InformixDialect(),
        'SQLite': SQLiteDialect(),
    }
    
    for name, dialect in dialects.items():
        print(f"\n🔹 {name}:")
        translated = dialect.translate(sql)
        print(translated)


def demonstrate_date_functions():
    """Demonstra tradução de funções de data."""
    print_section("Funções de Data - Tradução Multi-Banco")
    
    sql = "SELECT DATE_ADD(created_at, INTERVAL 7 DAY) AS next_week FROM orders"
    
    print("\n📝 SQL Padrão:")
    print(sql)
    
    dialects = {
        'MySQL': MySQLDialect(),
        'PostgreSQL': PostgreSQLDialect(),
        'Oracle': OracleDialect(),
        'SQL Server': SQLServerDialect(),
        'DB2': DB2Dialect(),
        'Informix': InformixDialect(),
        'SQLite': SQLiteDialect(),
    }
    
    for name, dialect in dialects.items():
        print(f"\n🔹 {name}:")
        translated = dialect.translate(sql)
        print(translated)


def demonstrate_string_concat():
    """Demonstra tradução de concatenação de strings."""
    print_section("Concatenação de Strings - Tradução Multi-Banco")
    
    sql = "SELECT CONCAT(first_name, ' ', last_name) AS full_name FROM users"
    
    print("\n📝 SQL Padrão:")
    print(sql)
    
    dialects = {
        'MySQL': MySQLDialect(),
        'PostgreSQL': PostgreSQLDialect(),
        'Oracle': OracleDialect(),
        'SQL Server': SQLServerDialect(),
        'DB2': DB2Dialect(),
        'Informix': InformixDialect(),
        'SQLite': SQLiteDialect(),
    }
    
    for name, dialect in dialects.items():
        print(f"\n🔹 {name}:")
        translated = dialect.translate(sql)
        print(translated)


def main():
    """Executa todas as demonstrações."""
    print("\n" + "🌉" * 35)
    print("  SQLBridge - Demonstração Multi-Banco de Dados")
    print("🌉" * 35)
    
    demonstrate_create_table()
    demonstrate_limit_offset()
    demonstrate_date_functions()
    demonstrate_string_concat()
    
    print("\n" + "=" * 70)
    print("✅ Demonstração concluída!")
    print("=" * 70)
    print("\nComo você pode ver, o mesmo SQL padrão é traduzido")
    print("automaticamente para a sintaxe específica de cada banco!")
    print()


if __name__ == "__main__":
    main()
