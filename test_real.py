#!/usr/bin/env python
"""
Script de teste com SQLite real para validar SQLBridge.
Execute: python test_real.py
"""

import sqlite3
import sys
from pathlib import Path

# Adicionar sqlbridge ao path
sys.path.insert(0, str(Path(__file__).parent))

from sqlbridge import SQLBridge


def test_basic_operations():
    """Testa operações básicas."""
    print("🧪 Teste 1: Operações Básicas")
    print("-" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabela
    print("  ✓ Criando tabela users...")
    bridge.execute("""
        CREATE TABLE users (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(255) UNIQUE,
            is_active BOOLEAN DEFAULT TRUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Inserir dados
    print("  ✓ Inserindo usuários...")
    bridge.execute("INSERT INTO users (name, email) VALUES (?, ?)", ('Alice', 'alice@example.com'))
    bridge.execute("INSERT INTO users (name, email) VALUES (?, ?)", ('Bob', 'bob@example.com'))
    bridge.execute("INSERT INTO users (name, email) VALUES (?, ?)", ('Carol', 'carol@example.com'))
    
    # Consultar
    print("  ✓ Consultando usuários...")
    users = bridge.query("SELECT * FROM users WHERE is_active = 1")
    assert len(users) == 3, f"Esperado 3 usuários, encontrado {len(users)}"
    
    # Query one
    print("  ✓ Consultando usuário específico...")
    user = bridge.query_one("SELECT * FROM users WHERE email = ?", ('alice@example.com',))
    assert user is not None, "Usuário não encontrado"
    assert user[1] == 'Alice', f"Nome incorreto: {user[1]}"
    
    bridge.close()
    print("  ✅ Teste 1 PASSOU!\n")


def test_ctes():
    """Testa CTEs (Common Table Expressions)."""
    print("🧪 Teste 2: CTEs (Common Table Expressions)")
    print("-" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabela
    bridge.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT,
            department TEXT,
            salary REAL
        )
    """)
    
    # Inserir dados
    print("  ✓ Inserindo funcionários...")
    employees = [
        (1, 'Alice', 'TI', 8000),
        (2, 'Bob', 'TI', 6000),
        (3, 'Carol', 'RH', 7000),
        (4, 'David', 'RH', 5000),
    ]
    
    for emp in employees:
        bridge.execute("INSERT INTO employees VALUES (?, ?, ?, ?)", emp)
    
    # CTE
    print("  ✓ Executando CTE...")
    results = bridge.query("""
        WITH dept_avg AS (
            SELECT department, AVG(salary) as avg_salary
            FROM employees
            GROUP BY department
        )
        SELECT e.name, e.salary, d.avg_salary
        FROM employees e
        JOIN dept_avg d ON e.department = d.department
        WHERE e.salary > d.avg_salary
    """)
    
    assert len(results) == 2, f"Esperado 2 resultados, encontrado {len(results)}"
    print(f"  ✓ Funcionários acima da média: {len(results)}")
    
    bridge.close()
    print("  ✅ Teste 2 PASSOU!\n")


def test_window_functions():
    """Testa Window Functions."""
    print("🧪 Teste 3: Window Functions")
    print("-" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabela
    bridge.execute("""
        CREATE TABLE sales (
            id INTEGER PRIMARY KEY,
            salesperson TEXT,
            amount REAL,
            sale_date TEXT
        )
    """)
    
    # Inserir dados
    print("  ✓ Inserindo vendas...")
    sales = [
        (1, 'Alice', 1000, '2024-01-01'),
        (2, 'Alice', 1500, '2024-01-02'),
        (3, 'Bob', 1200, '2024-01-01'),
        (4, 'Bob', 1800, '2024-01-02'),
    ]
    
    for sale in sales:
        bridge.execute("INSERT INTO sales VALUES (?, ?, ?, ?)", sale)
    
    # Window Function
    print("  ✓ Executando Window Function (ROW_NUMBER)...")
    results = bridge.query("""
        SELECT 
            salesperson,
            amount,
            ROW_NUMBER() OVER (PARTITION BY salesperson ORDER BY amount DESC) as rank
        FROM sales
        ORDER BY salesperson, rank
    """)
    
    assert len(results) == 4, f"Esperado 4 resultados, encontrado {len(results)}"
    assert results[0][2] == 1, "Ranking incorreto"
    print(f"  ✓ Rankings calculados corretamente")
    
    bridge.close()
    print("  ✅ Teste 3 PASSOU!\n")


def test_translation():
    """Testa tradução de SQL."""
    print("🧪 Teste 4: Tradução de SQL")
    print("-" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn, debug=False)
    
    # Testar tradução de AUTO_INCREMENT
    print("  ✓ Testando tradução AUTO_INCREMENT...")
    sql = "CREATE TABLE test (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
    translated = bridge.translate(sql)
    assert "AUTOINCREMENT" in translated, "AUTO_INCREMENT não foi traduzido"
    print(f"    Original: {sql}")
    print(f"    Traduzido: {translated}")
    
    # Testar tradução de BOOLEAN
    print("  ✓ Testando tradução BOOLEAN...")
    sql = "CREATE TABLE test (active BOOLEAN)"
    translated = bridge.translate(sql)
    assert "INTEGER" in translated, "BOOLEAN não foi traduzido"
    print(f"    Original: {sql}")
    print(f"    Traduzido: {translated}")
    
    bridge.close()
    print("  ✅ Teste 4 PASSOU!\n")


def test_context_manager():
    """Testa context manager."""
    print("🧪 Teste 5: Context Manager")
    print("-" * 60)
    
    conn = sqlite3.connect(':memory:')
    
    print("  ✓ Usando 'with' statement...")
    with SQLBridge(conn) as bridge:
        bridge.execute("CREATE TABLE test (id INTEGER PRIMARY KEY)")
        results = bridge.query("SELECT * FROM test")
        assert results == [], "Tabela deveria estar vazia"
    
    print("  ✅ Teste 5 PASSOU!\n")


def test_execute_script():
    """Testa execução de script."""
    print("🧪 Teste 6: Execute Script")
    print("-" * 60)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    print("  ✓ Executando script SQL...")
    script = """
        CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);
        CREATE TABLE posts (id INTEGER PRIMARY KEY, user_id INTEGER);
        INSERT INTO users (name) VALUES ('Alice');
        INSERT INTO users (name) VALUES ('Bob');
    """
    
    bridge.execute_script(script)
    
    users = bridge.query("SELECT * FROM users")
    assert len(users) == 2, f"Esperado 2 usuários, encontrado {len(users)}"
    
    bridge.close()
    print("  ✅ Teste 6 PASSOU!\n")


def main():
    """Executa todos os testes."""
    print("\n" + "=" * 60)
    print("  SQLBridge - Testes com SQLite Real")
    print("=" * 60 + "\n")
    
    try:
        test_basic_operations()
        test_ctes()
        test_window_functions()
        test_translation()
        test_context_manager()
        test_execute_script()
        
        print("=" * 60)
        print("  ✅ TODOS OS TESTES PASSARAM!")
        print("=" * 60)
        print("\n🎉 SQLBridge está funcionando perfeitamente!\n")
        return 0
        
    except AssertionError as e:
        print(f"\n❌ ERRO: {e}\n")
        return 1
    except Exception as e:
        print(f"\n❌ ERRO INESPERADO: {e}\n")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
