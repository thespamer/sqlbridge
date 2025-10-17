"""
Testes para CTEs e Window Functions.
"""

import pytest
import sqlite3
from sqlbridge import SQLBridge


class TestCTEs:
    """Testes para Common Table Expressions."""
    
    def setup_method(self):
        """Cria conexão SQLite para testes."""
        self.conn = sqlite3.connect(':memory:')
        self.bridge = SQLBridge(self.conn, dialect='sqlite')
        
        # Criar tabela de teste
        self.bridge.execute("""
            CREATE TABLE employees (
                id INTEGER PRIMARY KEY,
                name TEXT,
                department TEXT,
                salary REAL
            )
        """)
        
        # Inserir dados
        employees = [
            (1, 'Alice', 'TI', 8000),
            (2, 'Bob', 'TI', 6000),
            (3, 'Carol', 'RH', 7000),
            (4, 'David', 'RH', 5000),
        ]
        
        for emp in employees:
            self.bridge.execute("INSERT INTO employees VALUES (?, ?, ?, ?)", emp)
    
    def teardown_method(self):
        """Fecha conexão."""
        self.conn.close()
    
    def test_simple_cte(self):
        """Testa CTE simples."""
        sql = """
            WITH dept_avg AS (
                SELECT department, AVG(salary) as avg_salary
                FROM employees
                GROUP BY department
            )
            SELECT * FROM dept_avg ORDER BY department
        """
        
        results = self.bridge.query(sql)
        assert len(results) == 2
        assert results[0][0] == 'RH'
        assert results[1][0] == 'TI'
    
    def test_cte_with_join(self):
        """Testa CTE com JOIN."""
        sql = """
            WITH dept_stats AS (
                SELECT 
                    department,
                    AVG(salary) as avg_salary,
                    COUNT(*) as emp_count
                FROM employees
                GROUP BY department
            )
            SELECT 
                e.name,
                e.salary,
                d.avg_salary
            FROM employees e
            JOIN dept_stats d ON e.department = d.department
            WHERE e.salary > d.avg_salary
        """
        
        results = self.bridge.query(sql)
        # Alice (8000) > média TI (7000)
        # Carol (7000) > média RH (6000)
        assert len(results) == 2
    
    def test_recursive_cte(self):
        """Testa CTE recursivo."""
        # Criar tabela hierárquica
        self.bridge.execute("""
            CREATE TABLE org_chart (
                id INTEGER PRIMARY KEY,
                name TEXT,
                manager_id INTEGER
            )
        """)
        
        hierarchy = [
            (1, 'CEO', None),
            (2, 'CTO', 1),
            (3, 'Dev', 2),
        ]
        
        for item in hierarchy:
            self.bridge.execute("INSERT INTO org_chart VALUES (?, ?, ?)", item)
        
        sql = """
            WITH RECURSIVE hierarchy AS (
                SELECT id, name, manager_id, 0 as level
                FROM org_chart
                WHERE manager_id IS NULL
                
                UNION ALL
                
                SELECT o.id, o.name, o.manager_id, h.level + 1
                FROM org_chart o
                JOIN hierarchy h ON o.manager_id = h.id
            )
            SELECT * FROM hierarchy ORDER BY level
        """
        
        results = self.bridge.query(sql)
        assert len(results) == 3
        assert results[0][3] == 0  # CEO level 0
        assert results[1][3] == 1  # CTO level 1
        assert results[2][3] == 2  # Dev level 2


class TestWindowFunctions:
    """Testes para Window Functions."""
    
    def setup_method(self):
        """Cria conexão SQLite para testes."""
        self.conn = sqlite3.connect(':memory:')
        self.bridge = SQLBridge(self.conn, dialect='sqlite')
        
        # Criar tabela de vendas
        self.bridge.execute("""
            CREATE TABLE sales (
                id INTEGER PRIMARY KEY,
                salesperson TEXT,
                amount REAL,
                sale_date TEXT
            )
        """)
        
        # Inserir dados
        sales = [
            (1, 'Alice', 1000, '2024-01-01'),
            (2, 'Alice', 1500, '2024-01-02'),
            (3, 'Bob', 1200, '2024-01-01'),
            (4, 'Bob', 1800, '2024-01-02'),
        ]
        
        for sale in sales:
            self.bridge.execute("INSERT INTO sales VALUES (?, ?, ?, ?)", sale)
    
    def teardown_method(self):
        """Fecha conexão."""
        self.conn.close()
    
    def test_row_number(self):
        """Testa ROW_NUMBER()."""
        sql = """
            SELECT 
                salesperson,
                amount,
                ROW_NUMBER() OVER (PARTITION BY salesperson ORDER BY amount DESC) as rank
            FROM sales
            ORDER BY salesperson, rank
        """
        
        results = self.bridge.query(sql)
        assert len(results) == 4
        # Alice: 1500 (rank 1), 1000 (rank 2)
        assert results[0][2] == 1  # Alice maior venda
        assert results[1][2] == 2  # Alice menor venda
    
    def test_sum_window(self):
        """Testa SUM() com OVER."""
        sql = """
            SELECT 
                salesperson,
                amount,
                SUM(amount) OVER (PARTITION BY salesperson ORDER BY sale_date) as running_total
            FROM sales
            ORDER BY salesperson, sale_date
        """
        
        results = self.bridge.query(sql)
        # Alice: 1000, 2500 (1000+1500)
        assert results[0][2] == 1000
        assert results[1][2] == 2500
    
    def test_avg_window(self):
        """Testa AVG() com OVER."""
        sql = """
            SELECT 
                salesperson,
                amount,
                AVG(amount) OVER (PARTITION BY salesperson) as avg_amount
            FROM sales
        """
        
        results = self.bridge.query(sql)
        # Alice média: (1000 + 1500) / 2 = 1250
        # Bob média: (1200 + 1800) / 2 = 1500
        
        alice_results = [r for r in results if r[0] == 'Alice']
        bob_results = [r for r in results if r[0] == 'Bob']
        
        assert alice_results[0][2] == 1250
        assert bob_results[0][2] == 1500
    
    def test_lag_lead(self):
        """Testa LAG() e LEAD()."""
        sql = """
            SELECT 
                salesperson,
                amount,
                sale_date,
                LAG(amount, 1) OVER (PARTITION BY salesperson ORDER BY sale_date) as prev_amount,
                LEAD(amount, 1) OVER (PARTITION BY salesperson ORDER BY sale_date) as next_amount
            FROM sales
            ORDER BY salesperson, sale_date
        """
        
        results = self.bridge.query(sql)
        
        # Alice primeira venda: prev=NULL, next=1500
        assert results[0][3] is None
        assert results[0][4] == 1500
        
        # Alice segunda venda: prev=1000, next=NULL
        assert results[1][3] == 1000
        assert results[1][4] is None


class TestCrossDialectCTEWindow:
    """Testes de compatibilidade entre dialetos."""
    
    def test_cte_translation(self):
        """Verifica que CTEs são mantidas em todos os dialetos."""
        from sqlbridge.dialects import MySQLDialect, PostgreSQLDialect, OracleDialect
        
        sql = """
            WITH temp AS (
                SELECT * FROM users WHERE active = 1
            )
            SELECT * FROM temp
        """
        
        # CTEs são suportadas nativamente, não devem ser modificadas
        mysql = MySQLDialect().translate(sql)
        postgresql = PostgreSQLDialect().translate(sql)
        oracle = OracleDialect().translate(sql)
        
        assert "WITH temp AS" in mysql
        assert "WITH temp AS" in postgresql
        assert "WITH temp AS" in oracle
    
    def test_window_function_translation(self):
        """Verifica que Window Functions são mantidas."""
        from sqlbridge.dialects import MySQLDialect, PostgreSQLDialect
        
        sql = """
            SELECT 
                name,
                ROW_NUMBER() OVER (ORDER BY salary DESC) as rank
            FROM employees
        """
        
        # Window functions são suportadas nativamente
        mysql = MySQLDialect().translate(sql)
        postgresql = PostgreSQLDialect().translate(sql)
        
        assert "ROW_NUMBER() OVER" in mysql
        assert "ROW_NUMBER() OVER" in postgresql


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
