"""
Testes para a classe SQLBridge core.
"""

import pytest
import sqlite3
from sqlbridge import SQLBridge


class TestSQLBridgeCore:
    """Testes para funcionalidade core do SQLBridge."""
    
    def setup_method(self):
        """Cria conexão SQLite para testes."""
        self.conn = sqlite3.connect(':memory:')
        self.bridge = SQLBridge(self.conn, dialect='sqlite')
    
    def teardown_method(self):
        """Fecha conexão."""
        self.conn.close()
    
    def test_initialization(self):
        """Testa inicialização básica."""
        assert self.bridge.get_dialect_name() == 'sqlite'
        assert self.bridge.get_connection() == self.conn
    
    def test_auto_detection(self):
        """Testa detecção automática de dialeto."""
        bridge = SQLBridge(self.conn)  # dialect='auto'
        assert bridge.get_dialect_name() == 'sqlite'
    
    def test_translate(self):
        """Testa tradução de SQL."""
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT)"
        translated = self.bridge.translate(sql)
        assert "AUTOINCREMENT" in translated
    
    def test_execute_create_table(self):
        """Testa execução de CREATE TABLE."""
        sql = """
            CREATE TABLE users (
                id INTEGER AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                email VARCHAR(255),
                is_active BOOLEAN DEFAULT TRUE
            )
        """
        self.bridge.execute(sql)
        
        # Verificar que a tabela foi criada
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        result = cursor.fetchone()
        assert result is not None
        assert result[0] == 'users'
    
    def test_execute_insert_and_query(self):
        """Testa INSERT e SELECT."""
        # Criar tabela
        self.bridge.execute("""
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                price REAL
            )
        """)
        
        # Inserir dados
        self.bridge.execute("INSERT INTO products (name, price) VALUES (?, ?)", ('Product 1', 19.99))
        self.bridge.execute("INSERT INTO products (name, price) VALUES (?, ?)", ('Product 2', 29.99))
        
        # Consultar
        results = self.bridge.query("SELECT * FROM products ORDER BY id")
        assert len(results) == 2
        assert results[0][1] == 'Product 1'
        assert results[1][2] == 29.99
    
    def test_query_one(self):
        """Testa query_one."""
        self.bridge.execute("CREATE TABLE test (id INTEGER, value TEXT)")
        self.bridge.execute("INSERT INTO test VALUES (1, 'test')")
        
        result = self.bridge.query_one("SELECT * FROM test WHERE id = 1")
        assert result is not None
        assert result[0] == 1
        assert result[1] == 'test'
    
    def test_execute_many(self):
        """Testa execução de múltiplos statements."""
        statements = [
            "CREATE TABLE test1 (id INTEGER)",
            "CREATE TABLE test2 (id INTEGER)",
            "CREATE TABLE test3 (id INTEGER)",
        ]
        self.bridge.execute_many(statements)
        
        # Verificar que todas as tabelas foram criadas
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cursor.fetchall()]
        assert 'test1' in tables
        assert 'test2' in tables
        assert 'test3' in tables
    
    def test_execute_script(self):
        """Testa execução de script SQL."""
        script = """
            CREATE TABLE users (id INTEGER PRIMARY KEY);
            CREATE TABLE orders (id INTEGER PRIMARY KEY);
            INSERT INTO users VALUES (1);
        """
        self.bridge.execute_script(script)
        
        # Verificar
        result = self.bridge.query_one("SELECT COUNT(*) FROM users")
        assert result[0] == 1
    
    def test_context_manager(self):
        """Testa uso como context manager."""
        conn = sqlite3.connect(':memory:')
        
        with SQLBridge(conn, dialect='sqlite') as bridge:
            bridge.execute("CREATE TABLE test (id INTEGER)")
            result = bridge.query("SELECT name FROM sqlite_master WHERE type='table'")
            assert len(result) > 0
        
        # Conexão deve estar fechada
        with pytest.raises(sqlite3.ProgrammingError):
            conn.cursor()
    
    def test_debug_mode(self):
        """Testa modo debug."""
        bridge = SQLBridge(self.conn, dialect='sqlite', debug=True)
        
        # Deve imprimir informações (capturar stdout seria ideal, mas simplificado aqui)
        sql = "SELECT * FROM sqlite_master"
        translated = bridge.translate(sql)
        assert translated is not None


class TestSQLBridgeWithDifferentDialects:
    """Testa SQLBridge com diferentes dialetos (sem conexão real)."""
    
    def test_mysql_dialect(self):
        """Testa tradução para MySQL."""
        conn = sqlite3.connect(':memory:')
        bridge = SQLBridge(conn, dialect='mysql')
        
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT, is_active BOOLEAN)"
        translated = bridge.translate(sql)
        
        assert "AUTO_INCREMENT" in translated
        assert "TINYINT(1)" in translated
        
        conn.close()
    
    def test_postgresql_dialect(self):
        """Testa tradução para PostgreSQL."""
        conn = sqlite3.connect(':memory:')
        bridge = SQLBridge(conn, dialect='postgresql')
        
        sql = "CREATE TABLE users (id INTEGER AUTO_INCREMENT, is_active BOOLEAN)"
        translated = bridge.translate(sql)
        
        assert "SERIAL" in translated
        assert "BOOLEAN" in translated
        
        conn.close()
    
    def test_invalid_dialect(self):
        """Testa dialeto inválido."""
        conn = sqlite3.connect(':memory:')
        
        with pytest.raises(ValueError):
            SQLBridge(conn, dialect='invalid_db')
        
        conn.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
