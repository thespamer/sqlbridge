"""
Dialeto Oracle Database.
"""

import re
from .base import BaseDialect


class OracleDialect(BaseDialect):
    """Dialeto para Oracle Database."""
    
    name = "oracle"
    
    type_mappings = {
        "TINYINT": "NUMBER(3)",
        "SMALLINT": "NUMBER(5)",
        "MEDIUMINT": "NUMBER(7)",
        "INTEGER": "NUMBER(10)",
        "BIGINT": "NUMBER(19)",
        "BOOLEAN": "NUMBER(1)",
        "DATETIME": "TIMESTAMP",
        "TEXT": "CLOB",
        "MEDIUMTEXT": "CLOB",
        "LONGTEXT": "CLOB",
        "BLOB": "BLOB",
    }
    
    function_mappings = {
        "NOW": "SYSDATE",
        "CURRENT_TIMESTAMP": "SYSTIMESTAMP",
    }
    
    def _translate_auto_increment(self, sql: str) -> str:
        """
        Oracle usa SEQUENCES e TRIGGERS ou IDENTITY (12c+).
        Vamos usar GENERATED AS IDENTITY (Oracle 12c+).
        """
        # Converter INTEGER AUTO_INCREMENT para NUMBER GENERATED AS IDENTITY
        sql = re.sub(
            r'\b(INTEGER|BIGINT|SMALLINT)\s+AUTO_INCREMENT\b',
            r'NUMBER GENERATED AS IDENTITY',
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
        """
        Oracle 12c+ usa OFFSET ... ROWS FETCH NEXT ... ROWS ONLY.
        Versões antigas usam ROWNUM (mais complexo).
        """
        # Padrão: LIMIT n OFFSET m
        pattern = r'\bLIMIT\s+(\d+)\s+OFFSET\s+(\d+)\b'
        match = re.search(pattern, sql, flags=re.IGNORECASE)
        
        if match:
            limit = match.group(1)
            offset = match.group(2)
            
            # Substituir por sintaxe Oracle 12c+
            replacement = f"OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY"
            sql = re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
        else:
            # Padrão: LIMIT n (sem OFFSET)
            pattern = r'\bLIMIT\s+(\d+)\b'
            match = re.search(pattern, sql, flags=re.IGNORECASE)
            
            if match:
                limit = match.group(1)
                replacement = f"FETCH NEXT {limit} ROWS ONLY"
                sql = re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """Oracle usa NUMBER(1) para boolean."""
        sql = re.sub(
            r'\bBOOLEAN\b',
            'NUMBER(1)',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bTINYINT\s*\(\s*1\s*\)',
            'NUMBER(1)',
            sql,
            flags=re.IGNORECASE
        )
        
        # Traduzir TRUE/FALSE para 1/0
        sql = re.sub(r'\bTRUE\b', '1', sql, flags=re.IGNORECASE)
        sql = re.sub(r'\bFALSE\b', '0', sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """Oracle usa || para concatenação."""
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
        """Traduz funções de data para Oracle."""
        # Converter DATE_ADD(date, INTERVAL 7 DAY) para date + INTERVAL '7' DAY
        def replace_date_add(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().upper()
            
            return f"{date_expr} + INTERVAL '{interval_num}' {interval_unit}"
        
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
            
            return f"{date_expr} - INTERVAL '{interval_num}' {interval_unit}"
        
        sql = re.sub(
            r'DATE_SUB\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_sub,
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """Oracle usa aspas duplas."""
        return f'"{identifier}"'
    
    def format_placeholder(self, index: int) -> str:
        """Oracle usa :1, :2, etc."""
        return f":{index + 1}"
