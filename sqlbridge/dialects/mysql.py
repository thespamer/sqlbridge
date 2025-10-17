"""
Dialeto MySQL/MariaDB.
"""

import re
from .base import BaseDialect


class MySQLDialect(BaseDialect):
    """Dialeto para MySQL e MariaDB."""
    
    name = "mysql"
    
    type_mappings = {
        "SERIAL": "INTEGER AUTO_INCREMENT",
        "BOOLEAN": "TINYINT(1)",
        "DATETIME": "DATETIME",
        "TIMESTAMP": "TIMESTAMP",
    }
    
    function_mappings = {
        "CURRENT_TIMESTAMP": "CURRENT_TIMESTAMP",
        "NOW": "NOW()",
    }
    
    def _translate_auto_increment(self, sql: str) -> str:
        """MySQL usa AUTO_INCREMENT."""
        # Já é o padrão, não precisa traduzir
        return sql
    
    def _translate_limit_offset(self, sql: str) -> str:
        """MySQL usa LIMIT ... OFFSET ..."""
        # Já é o padrão, não precisa traduzir
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """MySQL usa TINYINT(1) para boolean."""
        sql = re.sub(
            r'\bBOOLEAN\b',
            'TINYINT(1)',
            sql,
            flags=re.IGNORECASE
        )
        
        # Traduzir TRUE/FALSE para 1/0
        sql = re.sub(r'\bTRUE\b', '1', sql, flags=re.IGNORECASE)
        sql = re.sub(r'\bFALSE\b', '0', sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """MySQL usa CONCAT()."""
        # Converter || para CONCAT quando usado para concatenação
        # Padrão: coluna1 || coluna2 || coluna3
        pattern = r"(\w+)\s*\|\|\s*(\w+)"
        
        def replace_concat(match):
            # Recursivamente converter múltiplas concatenações
            result = sql
            while '||' in result:
                result = re.sub(
                    r"(\w+|'[^']*')\s*\|\|\s*(\w+|'[^']*')",
                    r"CONCAT(\1, \2)",
                    result
                )
            return result
        
        # Apenas aplicar se houver ||
        if '||' in sql:
            # Substituir concatenações simples
            sql = re.sub(
                r"(\w+|'[^']*')\s*\|\|\s*(\w+|'[^']*')",
                r"CONCAT(\1, \2)",
                sql
            )
        
        return sql
    
    def _translate_date_functions(self, sql: str) -> str:
        """Traduz funções de data para MySQL."""
        # CURRENT_TIMESTAMP já é suportado
        
        # DATE_ADD já é nativo do MySQL
        # Exemplo: DATE_ADD(date, INTERVAL 7 DAY)
        
        # DATE_SUB já é nativo do MySQL
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """MySQL usa backticks."""
        return f"`{identifier}`"
    
    def format_placeholder(self, index: int) -> str:
        """MySQL usa %s para placeholders."""
        return "%s"
