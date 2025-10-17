"""
Exemplo avançado de uso do SQLBridge.
Demonstra recursos avançados e casos de uso reais.
"""

import sqlite3
from sqlbridge import SQLBridge


def example_context_manager():
    """Demonstra uso com context manager."""
    print("\n" + "=" * 60)
    print("1. Context Manager")
    print("=" * 60)
    
    conn = sqlite3.connect(':memory:')
    
    with SQLBridge(conn, dialect='sqlite') as bridge:
        bridge.execute("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL,
                stock INTEGER
            )
        """)
        
        bridge.execute(
            "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
            ('Laptop', 1299.99, 10)
        )
        
        products = bridge.query("SELECT * FROM products")
        print(f"✓ Produtos cadastrados: {len(products)}")
    
    print("✓ Conexão fechada automaticamente")


def example_batch_operations():
    """Demonstra operações em lote."""
    print("\n" + "=" * 60)
    print("2. Operações em Lote")
    print("=" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar múltiplas tabelas de uma vez
    statements = [
        """CREATE TABLE customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE
        )""",
        """CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            total REAL,
            created_at TEXT
        )""",
        """CREATE TABLE order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_name TEXT,
            quantity INTEGER,
            price REAL
        )""",
    ]
    
    bridge.execute_many(statements)
    print("✓ 3 tabelas criadas em lote")
    
    # Inserir dados
    bridge.execute("INSERT INTO customers (name, email) VALUES (?, ?)", 
                   ('João Silva', 'joao@example.com'))
    bridge.execute("INSERT INTO orders (customer_id, total, created_at) VALUES (?, ?, datetime('now'))",
                   (1, 299.99))
    
    print("✓ Dados inseridos")
    
    bridge.close()


def example_complex_queries():
    """Demonstra queries complexas."""
    print("\n" + "=" * 60)
    print("3. Queries Complexas")
    print("=" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar schema
    bridge.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT,
            salary REAL,
            hire_date TEXT
        )
    """)
    
    # Inserir dados de teste
    employees = [
        ('Ana Silva', 'TI', 5000.00, '2020-01-15'),
        ('Carlos Santos', 'TI', 6000.00, '2019-03-20'),
        ('Maria Costa', 'RH', 4500.00, '2021-06-10'),
        ('Pedro Oliveira', 'Vendas', 5500.00, '2020-08-05'),
        ('Julia Ferreira', 'TI', 7000.00, '2018-11-30'),
    ]
    
    for emp in employees:
        bridge.execute(
            "INSERT INTO employees (name, department, salary, hire_date) VALUES (?, ?, ?, ?)",
            emp
        )
    
    print("✓ 5 funcionários inseridos")
    
    # Query com agregação
    print("\n📊 Salário médio por departamento:")
    results = bridge.query("""
        SELECT department, AVG(salary) as avg_salary, COUNT(*) as total
        FROM employees
        GROUP BY department
        ORDER BY avg_salary DESC
    """)
    
    for row in results:
        print(f"  {row[0]}: R$ {row[1]:.2f} (Total: {row[2]} funcionários)")
    
    # Query com filtro e ordenação
    print("\n👥 Top 3 maiores salários:")
    results = bridge.query("""
        SELECT name, department, salary
        FROM employees
        ORDER BY salary DESC
        LIMIT 3
    """)
    
    for i, row in enumerate(results, 1):
        print(f"  {i}. {row[0]} ({row[1]}): R$ {row[2]:.2f}")
    
    bridge.close()


def example_translation_comparison():
    """Demonstra tradução para diferentes bancos."""
    print("\n" + "=" * 60)
    print("4. Comparação de Tradução")
    print("=" * 60)
    
    sql = """
        CREATE TABLE analytics (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            event_name VARCHAR(100),
            user_id INTEGER,
            is_premium BOOLEAN DEFAULT FALSE,
            event_data TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """
    
    print("\n📝 SQL Original:")
    print(sql)
    
    # Simular tradução para diferentes bancos
    from sqlbridge.dialects import MySQLDialect, PostgreSQLDialect, SQLServerDialect
    
    dialects = {
        'MySQL': MySQLDialect(),
        'PostgreSQL': PostgreSQLDialect(),
        'SQL Server': SQLServerDialect(),
    }
    
    for name, dialect in dialects.items():
        print(f"\n🔹 Traduzido para {name}:")
        translated = dialect.translate(sql)
        # Mostrar apenas as diferenças principais
        if 'SERIAL' in translated:
            print("  ✓ AUTO_INCREMENT → SERIAL")
        if 'IDENTITY' in translated:
            print("  ✓ AUTO_INCREMENT → IDENTITY(1,1)")
        if 'BOOLEAN' in translated and name == 'PostgreSQL':
            print("  ✓ Mantém tipo BOOLEAN nativo")
        if 'BIT' in translated:
            print("  ✓ BOOLEAN → BIT")
        if 'TINYINT(1)' in translated:
            print("  ✓ BOOLEAN → TINYINT(1)")


def example_migration_script():
    """Demonstra uso em script de migração."""
    print("\n" + "=" * 60)
    print("5. Script de Migração")
    print("=" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn, debug=False)
    
    # Script de migração completo
    migration_script = """
        CREATE TABLE users (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE posts (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            title VARCHAR(200) NOT NULL,
            content TEXT,
            published BOOLEAN DEFAULT FALSE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE comments (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """
    
    print("Executando script de migração...")
    bridge.execute_script(migration_script)
    print("✓ Script executado com sucesso!")
    
    # Verificar tabelas criadas
    tables = bridge.query(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )
    
    print(f"\n📋 Tabelas criadas ({len(tables)}):")
    for table in tables:
        print(f"  - {table[0]}")
    
    bridge.close()


def main():
    """Executa todos os exemplos avançados."""
    print("\n" + "🚀" * 30)
    print("  SQLBridge - Exemplos Avançados")
    print("🚀" * 30)
    
    example_context_manager()
    example_batch_operations()
    example_complex_queries()
    example_translation_comparison()
    example_migration_script()
    
    print("\n" + "=" * 60)
    print("✅ Todos os exemplos executados com sucesso!")
    print("=" * 60)


if __name__ == "__main__":
    main()
