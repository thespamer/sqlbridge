"""
Testes unitários para dialetos SQL.
"""

import pytest
from sqlbridge.dialects import (
    MySQLDialect,
    PostgreSQLDialect,
    OracleDialect,
    SQLServerDialect,
    DB2Dialect,
    InformixDialect,
    SQLiteDialect,
)


class TestMySQLDialect:
    """Testes para MySQL."""
    
    def setup_method(self):
        self.dialect = MySQLDialect()
    
    def test_auto_increment(self):
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
        result = self.dialect.translate(sql)
        assert "AUTO_INCREMENT" in result
    
    def test_boolean(self):
        sql = "CREATE TABLE users (is_active BOOLEAN)"
        result = self.dialect.translate(sql)
        assert "TINYINT(1)" in result
    
    def test_limit_offset(self):
        sql = "SELECT * FROM users LIMIT 10 OFFSET 20"
        result = self.dialect.translate(sql)
        assert "LIMIT 10 OFFSET 20" in result


class TestPostgreSQLDialect:
    """Testes para PostgreSQL."""
    
    def setup_method(self):
        self.dialect = PostgreSQLDialect()
    
    def test_auto_increment(self):
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
        result = self.dialect.translate(sql)
        assert "SERIAL" in result
        assert "AUTO_INCREMENT" not in result
    
    def test_boolean(self):
        sql = "CREATE TABLE users (is_active TINYINT(1))"
        result = self.dialect.translate(sql)
        assert "BOOLEAN" in result
    
    def test_string_concat(self):
        sql = "SELECT CONCAT(first_name, ' ', last_name) FROM users"
        result = self.dialect.translate(sql)
        assert "||" in result
        assert "CONCAT" not in result
    
    def test_date_add(self):
        sql = "SELECT DATE_ADD(created_at, INTERVAL 7 DAY) FROM orders"
        result = self.dialect.translate(sql)
        assert "+ INTERVAL '7 days'" in result.lower()


class TestOracleDialect:
    """Testes para Oracle."""
    
    def setup_method(self):
        self.dialect = OracleDialect()
    
    def test_auto_increment(self):
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
        result = self.dialect.translate(sql)
        assert "GENERATED AS IDENTITY" in result
    
    def test_types(self):
        sql = "CREATE TABLE test (id INTEGER, name TEXT, flag BOOLEAN)"
        result = self.dialect.translate(sql)
        assert "NUMBER(10)" in result
        assert "CLOB" in result
        assert "NUMBER(1)" in result
    
    def test_limit_offset(self):
        sql = "SELECT * FROM users LIMIT 10 OFFSET 20"
        result = self.dialect.translate(sql)
        assert "OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY" in result


class TestSQLServerDialect:
    """Testes para SQL Server."""
    
    def setup_method(self):
        self.dialect = SQLServerDialect()
    
    def test_auto_increment(self):
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
        result = self.dialect.translate(sql)
        assert "IDENTITY(1,1)" in result
    
    def test_boolean(self):
        sql = "CREATE TABLE users (is_active BOOLEAN)"
        result = self.dialect.translate(sql)
        assert "BIT" in result
    
    def test_string_concat(self):
        sql = "SELECT first_name || ' ' || last_name FROM users"
        result = self.dialect.translate(sql)
        assert "+" in result
        assert "||" not in result
    
    def test_date_add(self):
        sql = "SELECT DATE_ADD(created_at, INTERVAL 7 DAY) FROM orders"
        result = self.dialect.translate(sql)
        assert "DATEADD(day, 7, created_at)" in result


class TestDB2Dialect:
    """Testes para DB2."""
    
    def setup_method(self):
        self.dialect = DB2Dialect()
    
    def test_auto_increment(self):
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
        result = self.dialect.translate(sql)
        assert "GENERATED AS IDENTITY" in result
    
    def test_limit_offset(self):
        sql = "SELECT * FROM users LIMIT 10 OFFSET 20"
        result = self.dialect.translate(sql)
        assert "OFFSET 20 ROWS FETCH FIRST 10 ROWS ONLY" in result


class TestInformixDialect:
    """Testes para Informix."""
    
    def setup_method(self):
        self.dialect = InformixDialect()
    
    def test_auto_increment(self):
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
        result = self.dialect.translate(sql)
        assert "SERIAL" in result
    
    def test_boolean(self):
        sql = "CREATE TABLE users (is_active TINYINT(1))"
        result = self.dialect.translate(sql)
        assert "BOOLEAN" in result


class TestSQLiteDialect:
    """Testes para SQLite."""
    
    def setup_method(self):
        self.dialect = SQLiteDialect()
    
    def test_auto_increment(self):
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT PRIMARY KEY)"
        result = self.dialect.translate(sql)
        assert "AUTOINCREMENT" in result
    
    def test_boolean(self):
        sql = "CREATE TABLE users (is_active BOOLEAN)"
        result = self.dialect.translate(sql)
        assert "INTEGER" in result
    
    def test_date_add(self):
        sql = "SELECT DATE_ADD(created_at, INTERVAL 7 DAY) FROM orders"
        result = self.dialect.translate(sql)
        assert "datetime(created_at, '+7 days')" in result


class TestCrossDialect:
    """Testes comparativos entre dialetos."""
    
    def test_same_sql_different_outputs(self):
        """Verifica que o mesmo SQL gera saídas diferentes para cada banco."""
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT, is_active BOOLEAN)"
        
        mysql = MySQLDialect().translate(sql)
        postgresql = PostgreSQLDialect().translate(sql)
        oracle = OracleDialect().translate(sql)
        sqlserver = SQLServerDialect().translate(sql)
        
        # Todos devem ser diferentes
        dialects = [mysql, postgresql, oracle, sqlserver]
        assert len(set(dialects)) == len(dialects), "Dialetos devem gerar SQL diferente"
    
    def test_limit_offset_variations(self):
        """Testa variações de LIMIT/OFFSET."""
        sql = "SELECT * FROM users ORDER BY id LIMIT 10 OFFSET 20"
        
        results = {
            'mysql': MySQLDialect().translate(sql),
            'postgresql': PostgreSQLDialect().translate(sql),
            'oracle': OracleDialect().translate(sql),
            'sqlserver': SQLServerDialect().translate(sql),
            'db2': DB2Dialect().translate(sql),
        }
        
        # MySQL e PostgreSQL mantêm LIMIT/OFFSET
        assert "LIMIT 10 OFFSET 20" in results['mysql']
        assert "LIMIT 10 OFFSET 20" in results['postgresql']
        
        # Oracle, SQL Server e DB2 usam FETCH
        assert "FETCH" in results['oracle']
        assert "FETCH" in results['sqlserver']
        assert "FETCH" in results['db2']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
