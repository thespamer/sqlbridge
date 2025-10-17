"""
Dialeto Microsoft SQL Server.
"""

import re
from .base import BaseDialect


class SQLServerDialect(BaseDialect):
    """Dialeto para Microsoft SQL Server."""
    
    name = "sqlserver"
    
    type_mappings = {
        "TINYINT": "TINYINT",
        "BOOLEAN": "BIT",
        "DATETIME": "DATETIME2",
        "TEXT": "VARCHAR(MAX)",
        "MEDIUMTEXT": "VARCHAR(MAX)",
        "LONGTEXT": "VARCHAR(MAX)",
        "BLOB": "VARBINARY(MAX)",
    }
    
    function_mappings = {
        "NOW": "GETDATE()",
        "CURRENT_TIMESTAMP": "GETDATE()",
    }
    
    def _translate_auto_increment(self, sql: str) -> str:
        """SQL Server usa IDENTITY."""
        # Converter INTEGER AUTO_INCREMENT para INTEGER IDENTITY(1,1)
        sql = re.sub(
            r'\bINTEGER\s+AUTO_INCREMENT\b',
            'INTEGER IDENTITY(1,1)',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bBIGINT\s+AUTO_INCREMENT\b',
            'BIGINT IDENTITY(1,1)',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bSMALLINT\s+AUTO_INCREMENT\b',
            'SMALLINT IDENTITY(1,1)',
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
        SQL Server usa OFFSET ... ROWS FETCH NEXT ... ROWS ONLY.
        Requer ORDER BY.
        """
        # Padrão: LIMIT n OFFSET m
        pattern = r'\bLIMIT\s+(\d+)\s+OFFSET\s+(\d+)\b'
        match = re.search(pattern, sql, flags=re.IGNORECASE)
        
        if match:
            limit = match.group(1)
            offset = match.group(2)
            
            # Substituir por sintaxe SQL Server
            replacement = f"OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY"
            sql = re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
        else:
            # Padrão: LIMIT n (sem OFFSET)
            pattern = r'\bLIMIT\s+(\d+)\b'
            match = re.search(pattern, sql, flags=re.IGNORECASE)
            
            if match:
                limit = match.group(1)
                # SQL Server requer OFFSET mesmo que seja 0
                replacement = f"OFFSET 0 ROWS FETCH NEXT {limit} ROWS ONLY"
                sql = re.sub(pattern, replacement, sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """SQL Server usa BIT para boolean."""
        sql = re.sub(
            r'\bBOOLEAN\b',
            'BIT',
            sql,
            flags=re.IGNORECASE
        )
        
        sql = re.sub(
            r'\bTINYINT\s*\(\s*1\s*\)',
            'BIT',
            sql,
            flags=re.IGNORECASE
        )
        
        # Traduzir TRUE/FALSE para 1/0
        sql = re.sub(r'\bTRUE\b', '1', sql, flags=re.IGNORECASE)
        sql = re.sub(r'\bFALSE\b', '0', sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """SQL Server usa + para concatenação."""
        # Converter CONCAT() para +
        def replace_concat(match):
            args = match.group(1)
            parts = [arg.strip() for arg in args.split(',')]
            return ' + '.join(parts)
        
        sql = re.sub(
            r'CONCAT\s*\((.*?)\)',
            replace_concat,
            sql,
            flags=re.IGNORECASE
        )
        
        # Converter || para +
        sql = re.sub(
            r'\|\|',
            '+',
            sql
        )
        
        return sql
    
    def _translate_date_functions(self, sql: str) -> str:
        """Traduz funções de data para SQL Server."""
        # Converter DATE_ADD(date, INTERVAL 7 DAY) para DATEADD(day, 7, date)
        def replace_date_add(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().lower()
            
            return f"DATEADD({interval_unit}, {interval_num}, {date_expr})"
        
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
            
            return f"DATEADD({interval_unit}, -{interval_num}, {date_expr})"
        
        sql = re.sub(
            r'DATE_SUB\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_sub,
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """SQL Server usa colchetes."""
        return f"[{identifier}]"
    
    def format_placeholder(self, index: int) -> str:
        """SQL Server usa ? ou @p1, @p2, etc."""
        return "?"
