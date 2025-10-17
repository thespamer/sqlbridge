"""
Dialeto IBM Informix.
"""

import re
from .base import BaseDialect


class InformixDialect(BaseDialect):
    """Dialeto para IBM Informix."""
    
    name = "informix"
    
    type_mappings = {
        "TINYINT": "SMALLINT",
        "MEDIUMINT": "INTEGER",
        "BOOLEAN": "BOOLEAN",
        "DATETIME": "DATETIME YEAR TO FRACTION",
        "TIMESTAMP": "DATETIME YEAR TO FRACTION",
        "TEXT": "TEXT",
        "MEDIUMTEXT": "TEXT",
        "LONGTEXT": "TEXT",
        "BLOB": "BYTE",
    }
    
    function_mappings = {
        "NOW": "CURRENT",
        "CURRENT_TIMESTAMP": "CURRENT",
    }
    
    def _translate_auto_increment(self, sql: str) -> str:
        """Informix usa SERIAL."""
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
            'SERIAL',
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
        """Informix usa SKIP ... FIRST ..."""
        # Padrão: LIMIT n OFFSET m
        pattern = r'\bLIMIT\s+(\d+)\s+OFFSET\s+(\d+)\b'
        match = re.search(pattern, sql, flags=re.IGNORECASE)
        
        if match:
            limit = match.group(1)
            offset = match.group(2)
            
            # Informix usa SKIP ... FIRST ...
            # Precisa inserir antes do FROM
            # Padrão: SELECT ... FROM -> SELECT SKIP m FIRST n ... FROM
            
            # Encontrar posição do FROM
            from_pattern = r'\bFROM\b'
            from_match = re.search(from_pattern, sql, flags=re.IGNORECASE)
            
            if from_match:
                # Inserir SKIP FIRST antes do FROM
                pos = from_match.start()
                sql = sql[:pos] + f"SKIP {offset} FIRST {limit} " + sql[pos:]
                
                # Remover LIMIT OFFSET original
                sql = re.sub(pattern, '', sql, flags=re.IGNORECASE)
        else:
            # Padrão: LIMIT n (sem OFFSET)
            pattern = r'\bLIMIT\s+(\d+)\b'
            match = re.search(pattern, sql, flags=re.IGNORECASE)
            
            if match:
                limit = match.group(1)
                
                # Encontrar posição do FROM
                from_pattern = r'\bFROM\b'
                from_match = re.search(from_pattern, sql, flags=re.IGNORECASE)
                
                if from_match:
                    pos = from_match.start()
                    sql = sql[:pos] + f"FIRST {limit} " + sql[pos:]
                    
                    # Remover LIMIT original
                    sql = re.sub(pattern, '', sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """Informix tem tipo BOOLEAN nativo."""
        # Converter TINYINT(1) para BOOLEAN
        sql = re.sub(
            r'\bTINYINT\s*\(\s*1\s*\)',
            'BOOLEAN',
            sql,
            flags=re.IGNORECASE
        )
        
        # Informix suporta TRUE/FALSE nativamente
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """Informix usa || para concatenação."""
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
        """Traduz funções de data para Informix."""
        # Converter DATE_ADD(date, INTERVAL 7 DAY) para date + 7 UNITS DAY
        def replace_date_add(match):
            date_expr = match.group(1).strip()
            interval_num = match.group(2).strip()
            interval_unit = match.group(3).strip().upper()
            
            return f"{date_expr} + INTERVAL({interval_num}) {interval_unit} TO {interval_unit}"
        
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
            
            return f"{date_expr} - INTERVAL({interval_num}) {interval_unit} TO {interval_unit}"
        
        sql = re.sub(
            r'DATE_SUB\s*\(\s*([^,]+),\s*INTERVAL\s+(\d+)\s+(\w+)\s*\)',
            replace_date_sub,
            sql,
            flags=re.IGNORECASE
        )
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """Informix usa aspas duplas."""
        return f'"{identifier}"'
    
    def format_placeholder(self, index: int) -> str:
        """Informix usa ? para placeholders."""
        return "?"
