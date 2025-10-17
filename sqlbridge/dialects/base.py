"""
Classe base para dialetos SQL.
"""

import re
from typing import Dict, List, Tuple, Pattern


class BaseDialect:
    """
    Classe base abstrata para dialetos SQL.
    
    Cada dialeto específico deve herdar desta classe e implementar
    as traduções necessárias.
    """
    
    # Nome do dialeto
    name: str = "base"
    
    # Mapeamento de tipos de dados: padrão -> específico do banco
    type_mappings: Dict[str, str] = {}
    
    # Mapeamento de funções: padrão -> específico do banco
    function_mappings: Dict[str, str] = {}
    
    # Padrões regex para substituições complexas
    patterns: List[Tuple[Pattern, str]] = []
    
    def __init__(self):
        """Inicializa o dialeto."""
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compila padrões regex para melhor performance."""
        pass
    
    def translate(self, sql: str) -> str:
        """
        Traduz SQL padrão para o dialeto específico.
        
        Args:
            sql: SQL padrão
            
        Returns:
            SQL traduzido para o dialeto
        """
        # Aplicar traduções em ordem
        sql = self._translate_types(sql)
        sql = self._translate_functions(sql)
        sql = self._translate_auto_increment(sql)
        sql = self._translate_limit_offset(sql)
        sql = self._translate_boolean(sql)
        sql = self._translate_string_concat(sql)
        sql = self._translate_date_functions(sql)
        sql = self._translate_ctes(sql)
        sql = self._translate_window_functions(sql)
        sql = self._apply_patterns(sql)
        
        return sql
    
    def _translate_types(self, sql: str) -> str:
        """Traduz tipos de dados."""
        for standard_type, dialect_type in self.type_mappings.items():
            # Usar word boundaries para evitar substituições parciais
            pattern = r'\b' + re.escape(standard_type) + r'\b'
            sql = re.sub(pattern, dialect_type, sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_functions(self, sql: str) -> str:
        """Traduz funções SQL."""
        for standard_func, dialect_func in self.function_mappings.items():
            pattern = r'\b' + re.escape(standard_func) + r'\b'
            sql = re.sub(pattern, dialect_func, sql, flags=re.IGNORECASE)
        
        return sql
    
    def _translate_auto_increment(self, sql: str) -> str:
        """Traduz AUTO_INCREMENT. Deve ser sobrescrito por dialetos específicos."""
        return sql
    
    def _translate_limit_offset(self, sql: str) -> str:
        """Traduz LIMIT/OFFSET. Deve ser sobrescrito por dialetos específicos."""
        return sql
    
    def _translate_boolean(self, sql: str) -> str:
        """Traduz tipo BOOLEAN. Deve ser sobrescrito por dialetos específicos."""
        return sql
    
    def _translate_string_concat(self, sql: str) -> str:
        """Traduz concatenação de strings. Deve ser sobrescrito por dialetos específicos."""
        return sql
    
    def _translate_date_functions(self, sql: str) -> str:
        """Traduz funções de data/hora. Deve ser sobrescrito por dialetos específicos."""
        return sql
    
    def _translate_ctes(self, sql: str) -> str:
        """Traduz CTEs (Common Table Expressions). Suportado nativamente na maioria dos bancos."""
        # CTEs são suportadas nativamente em SQL:2003+
        # MySQL 8.0+, PostgreSQL 8.4+, Oracle 9i+, SQL Server 2005+, DB2, Informix
        return sql
    
    def _translate_window_functions(self, sql: str) -> str:
        """Traduz Window Functions. Suportado nativamente na maioria dos bancos modernos."""
        # Window functions são suportadas nativamente em SQL:2003+
        # Pode precisar de ajustes específicos em versões antigas
        return sql
    
    def _apply_patterns(self, sql: str) -> str:
        """Aplica padrões regex customizados."""
        for pattern, replacement in self.patterns:
            sql = pattern.sub(replacement, sql)
        
        return sql
    
    def quote_identifier(self, identifier: str) -> str:
        """
        Adiciona aspas ao identificador conforme o dialeto.
        
        Args:
            identifier: Nome de tabela, coluna, etc.
            
        Returns:
            Identificador com aspas apropriadas
        """
        # Padrão: aspas duplas (ANSI SQL)
        return f'"{identifier}"'
    
    def format_placeholder(self, index: int) -> str:
        """
        Formata placeholder para prepared statements.
        
        Args:
            index: Índice do parâmetro (0-based)
            
        Returns:
            Placeholder formatado
        """
        # Padrão: ? (DB-API 2.0)
        return "?"
