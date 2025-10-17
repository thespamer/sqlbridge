"""
Exemplos de CTEs (Common Table Expressions) e Window Functions com SQLBridge.
"""

import sqlite3
from sqlbridge import SQLBridge


def example_cte_basic():
    """Demonstra uso básico de CTEs."""
    print("\n" + "=" * 70)
    print("1. CTE Básico (Common Table Expression)")
    print("=" * 70)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabela de exemplo
    bridge.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            department TEXT,
            salary REAL,
            manager_id INTEGER
        )
    """)
    
    # Inserir dados
    employees = [
        ('Alice', 'TI', 8000, None),
        ('Bob', 'TI', 6000, 1),
        ('Carol', 'TI', 5500, 1),
        ('David', 'RH', 7000, None),
        ('Eve', 'RH', 5000, 4),
        ('Frank', 'Vendas', 6500, None),
    ]
    
    for emp in employees:
        bridge.execute(
            "INSERT INTO employees (name, department, salary, manager_id) VALUES (?, ?, ?, ?)",
            emp
        )
    
    print("✓ Dados inseridos")
    
    # Query com CTE
    print("\n📊 Usando CTE para calcular média salarial por departamento:")
    
    cte_query = """
        WITH dept_avg AS (
            SELECT 
                department,
                AVG(salary) as avg_salary
            FROM employees
            GROUP BY department
        )
        SELECT 
            e.name,
            e.department,
            e.salary,
            d.avg_salary,
            ROUND(e.salary - d.avg_salary, 2) as diff_from_avg
        FROM employees e
        JOIN dept_avg d ON e.department = d.department
        ORDER BY e.department, e.salary DESC
    """
    
    results = bridge.query(cte_query)
    
    print(f"\n{'Nome':<10} {'Dept':<10} {'Salário':<10} {'Média Dept':<12} {'Diferença':<10}")
    print("-" * 60)
    for row in results:
        print(f"{row[0]:<10} {row[1]:<10} R${row[2]:<9.2f} R${row[3]:<11.2f} R${row[4]:<9.2f}")
    
    bridge.close()


def example_cte_recursive():
    """Demonstra CTE recursivo."""
    print("\n" + "=" * 70)
    print("2. CTE Recursivo (Hierarquia de Funcionários)")
    print("=" * 70)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabela
    bridge.execute("""
        CREATE TABLE employees (
            id INTEGER PRIMARY KEY,
            name TEXT,
            manager_id INTEGER
        )
    """)
    
    # Inserir hierarquia
    hierarchy = [
        (1, 'CEO', None),
        (2, 'CTO', 1),
        (3, 'CFO', 1),
        (4, 'Dev Lead', 2),
        (5, 'Dev Senior', 4),
        (6, 'Dev Junior', 4),
        (7, 'Contador', 3),
    ]
    
    for emp in hierarchy:
        bridge.execute("INSERT INTO employees VALUES (?, ?, ?)", emp)
    
    print("✓ Hierarquia criada")
    
    # CTE recursivo para mostrar hierarquia
    print("\n🌳 Hierarquia organizacional:")
    
    recursive_cte = """
        WITH RECURSIVE employee_hierarchy AS (
            -- Caso base: CEO (sem gerente)
            SELECT id, name, manager_id, 0 as level, name as path
            FROM employees
            WHERE manager_id IS NULL
            
            UNION ALL
            
            -- Caso recursivo: subordinados
            SELECT 
                e.id,
                e.name,
                e.manager_id,
                eh.level + 1,
                eh.path || ' > ' || e.name
            FROM employees e
            JOIN employee_hierarchy eh ON e.manager_id = eh.id
        )
        SELECT level, name, path
        FROM employee_hierarchy
        ORDER BY level, name
    """
    
    results = bridge.query(recursive_cte)
    
    for row in results:
        level, name, path = row
        indent = "  " * level
        print(f"{indent}└─ {name}")
        print(f"{indent}   Caminho: {path}")
    
    bridge.close()


def example_window_functions():
    """Demonstra Window Functions."""
    print("\n" + "=" * 70)
    print("3. Window Functions (Funções de Janela)")
    print("=" * 70)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabela de vendas
    bridge.execute("""
        CREATE TABLE sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            salesperson TEXT,
            region TEXT,
            amount REAL,
            sale_date TEXT
        )
    """)
    
    # Inserir vendas
    sales_data = [
        ('Alice', 'Norte', 1000, '2024-01-15'),
        ('Alice', 'Norte', 1500, '2024-02-20'),
        ('Alice', 'Norte', 2000, '2024-03-10'),
        ('Bob', 'Sul', 1200, '2024-01-18'),
        ('Bob', 'Sul', 1800, '2024-02-25'),
        ('Carol', 'Norte', 900, '2024-01-20'),
        ('Carol', 'Norte', 1100, '2024-02-15'),
        ('David', 'Sul', 2500, '2024-01-22'),
    ]
    
    for sale in sales_data:
        bridge.execute(
            "INSERT INTO sales (salesperson, region, amount, sale_date) VALUES (?, ?, ?, ?)",
            sale
        )
    
    print("✓ Dados de vendas inseridos")
    
    # Query com Window Functions
    print("\n📈 Análise de vendas com Window Functions:")
    
    window_query = """
        SELECT 
            salesperson,
            region,
            amount,
            sale_date,
            -- Ranking por região
            ROW_NUMBER() OVER (PARTITION BY region ORDER BY amount DESC) as rank_in_region,
            -- Total acumulado por vendedor
            SUM(amount) OVER (PARTITION BY salesperson ORDER BY sale_date) as running_total,
            -- Média móvel
            AVG(amount) OVER (PARTITION BY salesperson ORDER BY sale_date 
                              ROWS BETWEEN 1 PRECEDING AND CURRENT ROW) as moving_avg,
            -- Total geral por região
            SUM(amount) OVER (PARTITION BY region) as region_total
        FROM sales
        ORDER BY region, amount DESC
    """
    
    results = bridge.query(window_query)
    
    print(f"\n{'Vendedor':<10} {'Região':<8} {'Valor':<10} {'Rank':<6} {'Total Acum':<12} {'Média Móvel':<12}")
    print("-" * 75)
    
    for row in results:
        print(f"{row[0]:<10} {row[1]:<8} R${row[2]:<9.2f} {row[4]:<6} R${row[5]:<11.2f} R${row[6]:<11.2f}")
    
    bridge.close()


def example_window_functions_advanced():
    """Demonstra Window Functions avançadas."""
    print("\n" + "=" * 70)
    print("4. Window Functions Avançadas (LAG, LEAD, NTILE)")
    print("=" * 70)
    
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabela de preços
    bridge.execute("""
        CREATE TABLE stock_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT,
            price REAL,
            trade_date TEXT
        )
    """)
    
    # Inserir preços
    prices = [
        ('AAPL', 150.00, '2024-01-01'),
        ('AAPL', 152.50, '2024-01-02'),
        ('AAPL', 151.00, '2024-01-03'),
        ('AAPL', 155.00, '2024-01-04'),
        ('AAPL', 153.50, '2024-01-05'),
    ]
    
    for price in prices:
        bridge.execute(
            "INSERT INTO stock_prices (symbol, price, trade_date) VALUES (?, ?, ?)",
            price
        )
    
    print("✓ Preços de ações inseridos")
    
    # Query com LAG e LEAD
    print("\n📊 Análise de variação de preços:")
    
    advanced_window = """
        SELECT 
            symbol,
            trade_date,
            price,
            -- Preço anterior
            LAG(price, 1) OVER (ORDER BY trade_date) as prev_price,
            -- Preço seguinte
            LEAD(price, 1) OVER (ORDER BY trade_date) as next_price,
            -- Variação percentual
            ROUND(((price - LAG(price, 1) OVER (ORDER BY trade_date)) / 
                   LAG(price, 1) OVER (ORDER BY trade_date) * 100), 2) as pct_change,
            -- Quartil
            NTILE(4) OVER (ORDER BY price) as quartile
        FROM stock_prices
        ORDER BY trade_date
    """
    
    results = bridge.query(advanced_window)
    
    print(f"\n{'Data':<12} {'Preço':<10} {'Anterior':<10} {'Próximo':<10} {'Variação %':<12} {'Quartil'}")
    print("-" * 75)
    
    for row in results:
        prev_price = f"R${row[3]:.2f}" if row[3] else "N/A"
        next_price = f"R${row[4]:.2f}" if row[4] else "N/A"
        pct_change = f"{row[5]:+.2f}%" if row[5] else "N/A"
        
        print(f"{row[1]:<12} R${row[2]:<9.2f} {prev_price:<10} {next_price:<10} {pct_change:<12} {row[6]}")
    
    bridge.close()


def main():
    """Executa todos os exemplos."""
    print("\n" + "🚀" * 35)
    print("  SQLBridge - CTEs e Window Functions")
    print("🚀" * 35)
    
    example_cte_basic()
    example_cte_recursive()
    example_window_functions()
    example_window_functions_advanced()
    
    print("\n" + "=" * 70)
    print("✅ Todos os exemplos executados com sucesso!")
    print("=" * 70)
    print("\n💡 Nota: CTEs e Window Functions são suportadas nativamente em:")
    print("   • MySQL 8.0+")
    print("   • PostgreSQL 8.4+ (CTEs) / 8.4+ (Window Functions)")
    print("   • Oracle 9i+ (CTEs) / 8.1.6+ (Window Functions)")
    print("   • SQL Server 2005+")
    print("   • DB2 v9.5+")
    print("   • SQLite 3.8.3+ (CTEs) / 3.25.0+ (Window Functions)")
    print()


if __name__ == "__main__":
    main()
