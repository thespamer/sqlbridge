"""
Dialeto SQLite.
"""

import re
from .base import BaseDialect


class SQLiteDialect(BaseDialect):
    """Dialeto para SQLite."""
    
    name = "sqlite"
    
    type_mappings = {
        "TINYINT": "INTEGER",
        "SMALLINT": "INTEGER",
        "MEDIUMINT": "INTEGER",
        "BIGINT": "INTEGER",
        "BOOLEAN": "INTEGER",
        "DATETIME": "TEXT",
        "TIMESTAMP": "TEXT",
        "TEXT": "TEXT",
        "BLOB": "BLOB",
    }
    
    function_mappings = {
        "NOW": "datetime('now')",
        "CURRENT_TIMESTAMP": "datetime('now')",
    }
    
    def _translate_auto_increment(self, sql: str) -> str:
        """SQLite usa AUTOINCREMENT."""
        # Converter INTEGER AUTO_INCREMENT para INTEGER PRIMARY KEY AUTOINCREMENT
        # Nota: Em SQLite, INTEGER PRIMARY KEY já é auto-incremento
        sql = re.sub(
            r'\bINTEGER\s+AUTO_INCREMENT\b',
            'INTEGER AUTOINCREMENT',
            sql,
            flags=re.IGNORECASE
        )
        
        # Remover outros tipos com AUTO_INCREMENT (SQLite só suporta INTEGER)
        sql = re.sub(
            r'\b(BIGINT|SMALLINT)\s+AUTO_INCREMENT\b',
            r'INTEGER AUTOINCREMENT',
            sql,
            flags=re.IGNORECASE
        )
        
        # Remover AUTO_INCREMENT standalone
        sql = re.sub(
            r'\bAUTO_INCREMENT\b',
            'AUTOINCREMENT',
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def _translate_limit_offset(self, sql: str) -> str:
        """SQLite usa LIMIT ... OFFSET ..."""
        # Já é o padrão, não precisa traduzir
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """SQLite usa INTEGER para boolean."""
        sql = re.sub(
            r'\bBOOLEAN\b',
            'INTEGER',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bTINYINT\s*\(\s*1\s*\)',
            'INTEGER',
            sql,
            flags=re.IGNORECASE
        )
        
        # Traduzir TRUE/FALSE para 1/0
        sql = re.sub(r'\bTRUE\b', '1', sql, flags=re.IGNORECASE)
        sql = re.sub(r'\bFALSE\b', '0', sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """SQLite usa || para concatenação."""
        # Converter CONCAT() para ||
        def replace_concat(match):
            args = match.group(1)
            parts = [arg.strip() for arg in args.split(',')]
            return ' || '.join(parts)
        
        sql = re.sub(
            r'CONCAT\s*\((.*?)\)',
            replace_concat,
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def _translate_date_functions(self, sql: str) -> str:
        """Traduz funções de data para SQLite."""
        # Converter DATE_ADD(date, INTERVAL 7 DAY) para datetime(date, '+7 days')
        def replace_date_add(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().lower()
            
            # Pluralizar unidade se necessário
            if interval_unit in ['day', 'month', 'year', 'hour', 'minute', 'second']:
                interval_unit += 's'
            
            return f"datetime({date_expr}, '+{interval_num} {interval_unit}')"
        
        sql = re.sub(
            r'DATE_ADD\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_add,
            sql,
            flags=re.IGNORECASE
        )
        
        # Converter DATE_SUB
        def replace_date_sub(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().lower()
            
            if interval_unit in ['day', 'month', 'year', 'hour', 'minute', 'second']:
                interval_unit += 's'
            
            return f"datetime({date_expr}, '-{interval_num} {interval_unit}')"
        
        sql = re.sub(
            r'DATE_SUB\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_sub,
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """SQLite usa aspas duplas ou colchetes."""
        return f'"{identifier}"'
    
    def format_placeholder(self, index: int) -> str:
        """SQLite usa ? para placeholders."""
        return "?"
