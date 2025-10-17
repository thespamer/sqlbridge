"""
SQLBridge - A biblioteca Python mais simples para abstração SQL multi-banco.

Escreva SQL padrão simples e SQLBridge traduz automaticamente para:
MySQL, PostgreSQL, Oracle, SQL Server, DB2, Informix, SQLite
"""

__version__ = "1.0.0"
__author__ = "SQLBridge Team"
__license__ = "MIT"

from .core import SQLBridge
from .detector import detect_dialect
from .query_builder import QueryBuilder, table, select, JoinType
from .dialects import (
    BaseDialect,
    MySQLDialect,
    PostgreSQLDialect,
    OracleDialect,
    SQLServerDialect,
    DB2Dialect,
    InformixDialect,
    SQLiteDialect,
)

__all__ = [
    "SQLBridge",
    "detect_dialect",
    "QueryBuilder",
    "table",
    "select",
    "JoinType",
    "BaseDialect",
    "MySQLDialect",
    "PostgreSQLDialect",
    "OracleDialect",
    "SQLServerDialect",
    "DB2Dialect",
    "InformixDialect",
    "SQLiteDialect",
]
