"""
Dialeto IBM DB2.
"""

import re
from .base import BaseDialect


class DB2Dialect(BaseDialect):
    """Dialeto para IBM DB2."""
    
    name = "db2"
    
    type_mappings = {
        "TINYINT": "SMALLINT",
        "MEDIUMINT": "INTEGER",
        "BOOLEAN": "SMALLINT",
        "DATETIME": "TIMESTAMP",
        "TEXT": "CLOB",
        "MEDIUMTEXT": "CLOB",
        "LONGTEXT": "CLOB",
        "BLOB": "BLOB",
    }
    
    function_mappings = {
        "NOW": "CURRENT TIMESTAMP",
        "CURRENT_TIMESTAMP": "CURRENT TIMESTAMP",
    }
    
    def _translate_auto_increment(self, sql: str) -> str:
        """DB2 usa GENERATED AS IDENTITY."""
        # Converter INTEGER AUTO_INCREMENT para INTEGER GENERATED AS IDENTITY
        sql = re.sub(
            r'\bINTEGER\s+AUTO_INCREMENT\b',
            'INTEGER GENERATED AS IDENTITY',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bBIGINT\s+AUTO_INCREMENT\b',
            'BIGINT GENERATED AS IDENTITY',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bSMALLINT\s+AUTO_INCREMENT\b',
            'SMALLINT GENERATED AS IDENTITY',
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
        """DB2 usa OFFSET ... ROWS FETCH FIRST ... ROWS ONLY."""
        # Padrão: LIMIT n OFFSET m
        pattern = r'\bLIMIT\s+(\d+)\s+OFFSET\s+(\d+)\b'
        match = re.search(pattern, sql, flags=re.IGNORECASE)
        
        if match:
            limit = match.group(1)
            offset = match.group(2)
            
            # Substituir por sintaxe DB2
            replacement = f"OFFSET {offset} ROWS FETCH FIRST {limit} ROWS ONLY"
            sql = re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
        else:
            # Padrão: LIMIT n (sem OFFSET)
            pattern = r'\bLIMIT\s+(\d+)\b'
            match = re.search(pattern, sql, flags=re.IGNORECASE)
            
            if match:
                limit = match.group(1)
                replacement = f"FETCH FIRST {limit} ROWS ONLY"
                sql = re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """DB2 usa SMALLINT para boolean."""
        sql = re.sub(
            r'\bBOOLEAN\b',
            'SMALLINT',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bTINYINT\s*\(\s*1\s*\)',
            'SMALLINT',
            sql,
            flags=re.IGNORECASE
        )
        
        # Traduzir TRUE/FALSE para 1/0
        sql = re.sub(r'\bTRUE\b', '1', sql, flags=re.IGNORECASE)
        sql = re.sub(r'\bFALSE\b', '0', sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """DB2 usa || ou CONCAT para concatenação."""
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
        """Traduz funções de data para DB2."""
        # Converter DATE_ADD(date, INTERVAL 7 DAY) para date + 7 DAYS
        def replace_date_add(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().upper()
            
            # Pluralizar unidade
            if not interval_unit.endswith('S'):
                interval_unit += 'S'
            
            return f"{date_expr} + {interval_num} {interval_unit}"
        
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
            interval_unit = match.group(3).strip().upper()
            
            if not interval_unit.endswith('S'):
                interval_unit += 'S'
            
            return f"{date_expr} - {interval_num} {interval_unit}"
        
        sql = re.sub(
            r'DATE_SUB\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_sub,
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """DB2 usa aspas duplas."""
        return f'"{identifier}"'
    
    def format_placeholder(self, index: int) -> str:
        """DB2 usa ? para placeholders."""
        return "?"
