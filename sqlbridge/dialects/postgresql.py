"""
Dialeto PostgreSQL.
"""

import re
from .base import BaseDialect


class PostgreSQLDialect(BaseDialect):
    """Dialeto para PostgreSQL."""
    
    name = "postgresql"
    
    type_mappings = {
        "TINYINT": "SMALLINT",
        "MEDIUMINT": "INTEGER",
        "DATETIME": "TIMESTAMP",
        "LONGTEXT": "TEXT",
        "MEDIUMTEXT": "TEXT",
        "TINYTEXT": "TEXT",
    }
    
    function_mappings = {
        "NOW": "NOW()",
        "CURRENT_TIMESTAMP": "CURRENT_TIMESTAMP",
    }
    
    def _translate_auto_increment(self, sql: str) -> str:
        """PostgreSQL usa SERIAL ou IDENTITY."""
        # Converter INTEGER AUTO_INCREMENT para SERIAL
        sql = re.sub(
            r'\bINTEGER\s+AUTO_INCREMENT\b',
            'SERIAL',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bBIGINT\s+AUTO_INCREMENT\b',
            'BIGSERIAL',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bSMALLINT\s+AUTO_INCREMENT\b',
            'SMALLSERIAL',
            sql,
            flags=re.IGNORECASE
        )
        
        # Remover AUTO_INCREMENT standalone
        sql = re.sub(
            r'\bAUTO_INCREMENT\b',
            '',
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def _translate_limit_offset(self, sql: str) -> str:
        """PostgreSQL usa LIMIT ... OFFSET ..."""
        # Já é o padrão, não precisa traduzir
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """PostgreSQL tem tipo BOOLEAN nativo."""
        # Converter TINYINT(1) para BOOLEAN
        sql = re.sub(
            r'\bTINYINT\s*\(\s*1\s*\)',
            'BOOLEAN',
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """PostgreSQL usa || para concatenação."""
        # Converter CONCAT() para ||
        # Padrão: CONCAT(a, b, c) -> a || b || c
        
        def replace_concat(match):
            args = match.group(1)
            # Dividir argumentos por vírgula (simplificado)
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
        """Traduz funções de data para PostgreSQL."""
        # Converter DATE_ADD(date, INTERVAL 7 DAY) para date + INTERVAL '7 days'
        def replace_date_add(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().lower()
            
            # Pluralizar unidade se necessário
            if interval_unit in ['day', 'month', 'year', 'hour', 'minute', 'second']:
                interval_unit += 's'
            
            return f"{date_expr} + INTERVAL '{interval_num} {interval_unit}'"
        
        sql = re.sub(
            r'DATE_ADD\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_add,
            sql,
            flags=re.IGNORECASE
        )
        
        # Converter DATE_SUB(date, INTERVAL 7 DAY) para date - INTERVAL '7 days'
        def replace_date_sub(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().lower()
            
            if interval_unit in ['day', 'month', 'year', 'hour', 'minute', 'second']:
                interval_unit += 's'
            
            return f"{date_expr} - INTERVAL '{interval_num} {interval_unit}'"
        
        sql = re.sub(
            r'DATE_SUB\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_sub,
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """PostgreSQL usa aspas duplas."""
        return f'"{identifier}"'
    
    def format_placeholder(self, index: int) -> str:
        """PostgreSQL usa $1, $2, etc."""
        return f"${index + 1}"
