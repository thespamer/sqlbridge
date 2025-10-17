"""
Dialetos SQL para diferentes bancos de dados.
"""

from .base import BaseDialect
from .mysql import MySQLDialect
from .postgresql import PostgreSQLDialect
from .oracle import OracleDialect
from .sqlserver import SQLServerDialect
from .db2 import DB2Dialect
from .informix import InformixDialect
from .sqlite import SQLiteDialect


DIALECT_MAP = {
    "mysql": MySQLDialect,
    "postgresql": PostgreSQLDialect,
    "postgres": PostgreSQLDialect,
    "oracle": OracleDialect,
    "sqlserver": SQLServerDialect,
    "mssql": SQLServerDialect,
    "db2": DB2Dialect,
    "informix": InformixDialect,
    "sqlite": SQLiteDialect,
}


def get_dialect_class(dialect_name: str):
    """
    Retorna a classe do dialeto baseado no nome.
    
    Args:
        dialect_name: Nome do dialeto
        
    Returns:
        Classe do dialeto
        
    Raises:
        ValueError: Se o dialeto não for suportado
    """
    dialect_name = dialect_name.lower()
    
    if dialect_name not in DIALECT_MAP:
        raise ValueError(
            f"Dialeto '{dialect_name}' não suportado. "
            f"Dialetos disponíveis: {', '.join(DIALECT_MAP.keys())}"
        )
    
    return DIALECT_MAP[dialect_name]


__all__ = [
    "BaseDialect",
    "MySQLDialect",
    "PostgreSQLDialect",
    "OracleDialect",
    "SQLServerDialect",
    "DB2Dialect",
    "InformixDialect",
    "SQLiteDialect",
    "get_dialect_class",
]
