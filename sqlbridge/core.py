"""
Core SQLBridge class - Interface principal da biblioteca.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
from .detector import detect_dialect
from .dialects import get_dialect_class
from .dialects.base import BaseDialect


class SQLBridge:
    """
    Classe principal para tradução e execução de SQL entre diferentes bancos.
    
    Exemplo:
        >>> import sqlite3
        >>> conn = sqlite3.connect(':memory:')
        >>> bridge = SQLBridge(conn)
        >>> bridge.execute("CREATE TABLE users (id INTEGER PRIMARY KEY AUTO_INCREMENT)")
    """
    
    connection: Any
    dialect_name: str
    dialect: BaseDialect
    debug: bool
    
    def __init__(
        self,
        connection: Any,
        dialect: str = "auto",
        debug: bool = False
    ) -> None:
        """
        Inicializa SQLBridge com uma conexão de banco de dados.
        
        Args:
            connection: Conexão DB-API 2.0 (psycopg2, mysql-connector, etc.)
            dialect: Nome do dialeto ('auto', 'mysql', 'postgresql', etc.)
            debug: Se True, imprime SQL original e traduzido
        """
        self.connection = connection
        self.debug = debug
        
        # Detectar dialeto automaticamente se necessário
        if dialect == "auto":
            dialect = detect_dialect(connection)
        
        self.dialect_name = dialect
        
        # Obter classe do dialeto
        dialect_class = get_dialect_class(dialect)
        self.dialect = dialect_class()
        
        if self.debug:
            print(f"[SQLBridge] Dialeto detectado: {self.dialect_name}")
    
    def translate(self, sql: str) -> str:
        """
        Traduz SQL padrão para o dialeto do banco conectado.
        
        Args:
            sql: SQL padrão a ser traduzido
            
        Returns:
            SQL traduzido para o dialeto específico
        """
        if self.debug:
            print(f"[SQLBridge] Original SQL:\n{sql}")
        
        translated = self.dialect.translate(sql)
        
        if self.debug:
            print(f"[SQLBridge] Translated SQL:\n{translated}")
        
        return translated
    
    def execute(
        self,
        sql: str,
        params: Optional[Union[Tuple, List, dict]] = None
    ) -> Any:
        """
        Traduz e executa SQL no banco de dados.
        
        Args:
            sql: SQL padrão a ser executado
            params: Parâmetros para prepared statement
            
        Returns:
            Cursor após execução
        """
        translated_sql = self.translate(sql)
        cursor = self.connection.cursor()
        
        if params:
            cursor.execute(translated_sql, params)
        else:
            cursor.execute(translated_sql)
        
        self.connection.commit()
        return cursor
    
    def query(
        self,
        sql: str,
        params: Optional[Union[Tuple, List, dict]] = None
    ) -> List[Tuple]:
        """
        Traduz, executa SQL e retorna todos os resultados.
        
        Args:
            sql: SQL SELECT a ser executado
            params: Parâmetros para prepared statement
            
        Returns:
            Lista de tuplas com os resultados
        """
        cursor = self.execute(sql, params)
        results = cursor.fetchall()
        cursor.close()
        return results
    
    def query_one(
        self,
        sql: str,
        params: Optional[Union[Tuple, List, dict]] = None
    ) -> Optional[Tuple]:
        """
        Traduz, executa SQL e retorna um único resultado.
        
        Args:
            sql: SQL SELECT a ser executado
            params: Parâmetros para prepared statement
            
        Returns:
            Tupla com o resultado ou None
        """
        cursor = self.execute(sql, params)
        result = cursor.fetchone()
        cursor.close()
        return result
    
    def execute_many(self, sql_statements: List[str]) -> None:
        """
        Executa múltiplos statements SQL em sequência.
        
        Args:
            sql_statements: Lista de SQL statements
        """
        for sql in sql_statements:
            self.execute(sql)
    
    def execute_script(self, script: str) -> None:
        """
        Executa um script SQL completo (múltiplos statements).
        
        Args:
            script: Script SQL com múltiplos statements separados por ';'
        """
        # Dividir script em statements individuais
        statements = [s.strip() for s in script.split(';') if s.strip()]
        self.execute_many(statements)
    
    def get_dialect_name(self) -> str:
        """Retorna o nome do dialeto em uso."""
        return self.dialect_name
    
    def get_connection(self) -> Any:
        """Retorna a conexão subjacente."""
        return self.connection
    
    def execute_builder(self, builder: Any) -> Any:
        """
        Executa um QueryBuilder.
        
        Args:
            builder: Instância de QueryBuilder
            
        Returns:
            Resultado da execução (para SELECT) ou None
        """
        from .query_builder import QueryBuilder
        
        if not isinstance(builder, QueryBuilder):
            raise TypeError("Esperado QueryBuilder")
        
        sql = builder.build()
        params = builder.get_params()
        
        # Determinar se é SELECT ou não
        if builder._query_type == 'SELECT':
            return self.query(sql, params if params else None)
        else:
            return self.execute(sql, params if params else None)
    
    def query_builder(self, table: str) -> Any:
        """
        Cria um QueryBuilder para esta conexão.
        
        Args:
            table: Nome da tabela
            
        Returns:
            QueryBuilder configurado
        """
        from .query_builder import QueryBuilder
        return QueryBuilder(table)
    
    def close(self) -> None:
        """Fecha a conexão com o banco de dados."""
        if self.connection:
            self.connection.close()
    
    def __enter__(self):
        """Suporte para context manager."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Fecha conexão ao sair do context manager."""
        self.close()
