"""
Query Builder Fluente para SQLBridge.

Permite construir queries SQL de forma programática e fluente,
com tradução automática para diferentes dialetos.
"""

from typing import Any, List, Optional, Union, Dict
from enum import Enum


class JoinType(Enum):
    """Tipos de JOIN suportados."""
    INNER = "INNER JOIN"
    LEFT = "LEFT JOIN"
    RIGHT = "RIGHT JOIN"
    FULL = "FULL OUTER JOIN"
    CROSS = "CROSS JOIN"


class QueryBuilder:
    """
    Construtor de queries SQL fluente.
    
    Exemplo:
        >>> query = (QueryBuilder('users')
        ...     .select('id', 'name', 'email')
        ...     .where('age', '>', 18)
        ...     .order_by('name')
        ...     .limit(10))
        >>> sql = query.build()
    """
    
    def __init__(self, table: str):
        """
        Inicializa o query builder.
        
        Args:
            table: Nome da tabela principal
        """
        self.table = table
        self._select_columns: List[str] = []
        self._where_conditions: List[str] = []
        self._where_params: List[Any] = []
        self._joins: List[str] = []
        self._group_by: List[str] = []
        self._having: List[str] = []
        self._order_by: List[str] = []
        self._limit_value: Optional[int] = None
        self._offset_value: Optional[int] = None
        self._distinct: bool = False
        self._query_type: str = 'SELECT'
        self._insert_data: Optional[Dict[str, Any]] = None
        self._update_data: Optional[Dict[str, Any]] = None
    
    def select(self, *columns: str) -> 'QueryBuilder':
        """
        Define as colunas a serem selecionadas.
        
        Args:
            *columns: Nomes das colunas
            
        Returns:
            Self para encadeamento
        """
        self._select_columns.extend(columns)
        self._query_type = 'SELECT'
        return self
    
    def distinct(self) -> 'QueryBuilder':
        """
        Adiciona DISTINCT à query.
        
        Returns:
            Self para encadeamento
        """
        self._distinct = True
        return self
    
    def where(self, column: str, operator: str, value: Any) -> 'QueryBuilder':
        """
        Adiciona condição WHERE.
        
        Args:
            column: Nome da coluna
            operator: Operador (=, >, <, >=, <=, !=, LIKE, IN, etc.)
            value: Valor para comparação
            
        Returns:
            Self para encadeamento
        """
        if operator.upper() == 'IN' and isinstance(value, (list, tuple)):
            placeholders = ', '.join(['?' for _ in value])
            self._where_conditions.append(f"{column} IN ({placeholders})")
            self._where_params.extend(value)
        elif operator.upper() == 'BETWEEN' and isinstance(value, (list, tuple)) and len(value) == 2:
            self._where_conditions.append(f"{column} BETWEEN ? AND ?")
            self._where_params.extend(value)
        elif operator.upper() == 'IS NULL':
            self._where_conditions.append(f"{column} IS NULL")
        elif operator.upper() == 'IS NOT NULL':
            self._where_conditions.append(f"{column} IS NOT NULL")
        else:
            self._where_conditions.append(f"{column} {operator} ?")
            self._where_params.append(value)
        return self
    
    def where_raw(self, condition: str, *params: Any) -> 'QueryBuilder':
        """
        Adiciona condição WHERE raw (SQL direto).
        
        Args:
            condition: Condição SQL
            *params: Parâmetros para a condição
            
        Returns:
            Self para encadeamento
        """
        self._where_conditions.append(condition)
        self._where_params.extend(params)
        return self
    
    def or_where(self, column: str, operator: str, value: Any) -> 'QueryBuilder':
        """
        Adiciona condição WHERE com OR.
        
        Args:
            column: Nome da coluna
            operator: Operador
            value: Valor
            
        Returns:
            Self para encadeamento
        """
        if self._where_conditions:
            last_condition = self._where_conditions[-1]
            self._where_conditions[-1] = f"({last_condition})"
            self._where_conditions.append("OR")
        
        self.where(column, operator, value)
        return self
    
    def join(self, table: str, condition: str, join_type: JoinType = JoinType.INNER) -> 'QueryBuilder':
        """
        Adiciona JOIN à query.
        
        Args:
            table: Tabela para join
            condition: Condição do join (ex: 'users.id = posts.user_id')
            join_type: Tipo de join
            
        Returns:
            Self para encadeamento
        """
        self._joins.append(f"{join_type.value} {table} ON {condition}")
        return self
    
    def left_join(self, table: str, condition: str) -> 'QueryBuilder':
        """Atalho para LEFT JOIN."""
        return self.join(table, condition, JoinType.LEFT)
    
    def right_join(self, table: str, condition: str) -> 'QueryBuilder':
        """Atalho para RIGHT JOIN."""
        return self.join(table, condition, JoinType.RIGHT)
    
    def inner_join(self, table: str, condition: str) -> 'QueryBuilder':
        """Atalho para INNER JOIN."""
        return self.join(table, condition, JoinType.INNER)
    
    def group_by(self, *columns: str) -> 'QueryBuilder':
        """
        Adiciona GROUP BY.
        
        Args:
            *columns: Colunas para agrupar
            
        Returns:
            Self para encadeamento
        """
        self._group_by.extend(columns)
        return self
    
    def having(self, condition: str, *params: Any) -> 'QueryBuilder':
        """
        Adiciona HAVING.
        
        Args:
            condition: Condição HAVING
            *params: Parâmetros
            
        Returns:
            Self para encadeamento
        """
        self._having.append(condition)
        self._where_params.extend(params)
        return self
    
    def order_by(self, column: str, direction: str = 'ASC') -> 'QueryBuilder':
        """
        Adiciona ORDER BY.
        
        Args:
            column: Coluna para ordenar
            direction: Direção (ASC ou DESC)
            
        Returns:
            Self para encadeamento
        """
        self._order_by.append(f"{column} {direction.upper()}")
        return self
    
    def limit(self, limit: int) -> 'QueryBuilder':
        """
        Define LIMIT.
        
        Args:
            limit: Número máximo de registros
            
        Returns:
            Self para encadeamento
        """
        self._limit_value = limit
        return self
    
    def offset(self, offset: int) -> 'QueryBuilder':
        """
        Define OFFSET.
        
        Args:
            offset: Número de registros para pular
            
        Returns:
            Self para encadeamento
        """
        self._offset_value = offset
        return self
    
    def insert(self, data: Dict[str, Any]) -> 'QueryBuilder':
        """
        Prepara INSERT.
        
        Args:
            data: Dicionário com colunas e valores
            
        Returns:
            Self para encadeamento
        """
        self._query_type = 'INSERT'
        self._insert_data = data
        return self
    
    def update(self, data: Dict[str, Any]) -> 'QueryBuilder':
        """
        Prepara UPDATE.
        
        Args:
            data: Dicionário com colunas e valores
            
        Returns:
            Self para encadeamento
        """
        self._query_type = 'UPDATE'
        self._update_data = data
        return self
    
    def delete(self) -> 'QueryBuilder':
        """
        Prepara DELETE.
        
        Returns:
            Self para encadeamento
        """
        self._query_type = 'DELETE'
        return self
    
    def build(self) -> str:
        """
        Constrói a query SQL.
        
        Returns:
            String SQL
        """
        if self._query_type == 'SELECT':
            return self._build_select()
        elif self._query_type == 'INSERT':
            return self._build_insert()
        elif self._query_type == 'UPDATE':
            return self._build_update()
        elif self._query_type == 'DELETE':
            return self._build_delete()
        else:
            raise ValueError(f"Tipo de query inválido: {self._query_type}")
    
    def _build_select(self) -> str:
        """Constrói SELECT."""
        parts = []
        
        # SELECT
        distinct = "DISTINCT " if self._distinct else ""
        columns = ", ".join(self._select_columns) if self._select_columns else "*"
        parts.append(f"SELECT {distinct}{columns}")
        
        # FROM
        parts.append(f"FROM {self.table}")
        
        # JOINs
        if self._joins:
            parts.extend(self._joins)
        
        # WHERE
        if self._where_conditions:
            where_clause = " AND ".join(self._where_conditions)
            parts.append(f"WHERE {where_clause}")
        
        # GROUP BY
        if self._group_by:
            parts.append(f"GROUP BY {', '.join(self._group_by)}")
        
        # HAVING
        if self._having:
            parts.append(f"HAVING {' AND '.join(self._having)}")
        
        # ORDER BY
        if self._order_by:
            parts.append(f"ORDER BY {', '.join(self._order_by)}")
        
        # LIMIT/OFFSET
        if self._limit_value is not None:
            parts.append(f"LIMIT {self._limit_value}")
        if self._offset_value is not None:
            parts.append(f"OFFSET {self._offset_value}")
        
        return " ".join(parts)
    
    def _build_insert(self) -> str:
        """Constrói INSERT."""
        if not self._insert_data:
            raise ValueError("Nenhum dado para INSERT")
        
        columns = ", ".join(self._insert_data.keys())
        placeholders = ", ".join(["?" for _ in self._insert_data])
        
        return f"INSERT INTO {self.table} ({columns}) VALUES ({placeholders})"
    
    def _build_update(self) -> str:
        """Constrói UPDATE."""
        if not self._update_data:
            raise ValueError("Nenhum dado para UPDATE")
        
        set_clause = ", ".join([f"{col} = ?" for col in self._update_data.keys()])
        parts = [f"UPDATE {self.table}", f"SET {set_clause}"]
        
        if self._where_conditions:
            where_clause = " AND ".join(self._where_conditions)
            parts.append(f"WHERE {where_clause}")
        
        return " ".join(parts)
    
    def _build_delete(self) -> str:
        """Constrói DELETE."""
        parts = [f"DELETE FROM {self.table}"]
        
        if self._where_conditions:
            where_clause = " AND ".join(self._where_conditions)
            parts.append(f"WHERE {where_clause}")
        
        return " ".join(parts)
    
    def get_params(self) -> List[Any]:
        """
        Retorna os parâmetros da query.
        
        Returns:
            Lista de parâmetros
        """
        if self._query_type == 'INSERT' and self._insert_data:
            return list(self._insert_data.values())
        elif self._query_type == 'UPDATE' and self._update_data:
            return list(self._update_data.values()) + self._where_params
        else:
            return self._where_params
    
    def __str__(self) -> str:
        """Retorna a query SQL."""
        return self.build()
    
    def __repr__(self) -> str:
        """Representação do objeto."""
        return f"QueryBuilder(table='{self.table}', type='{self._query_type}')"


# Funções auxiliares para criar queries rapidamente
def select(*columns: str) -> QueryBuilder:
    """
    Cria um QueryBuilder para SELECT sem especificar tabela ainda.
    
    Args:
        *columns: Colunas a selecionar
        
    Returns:
        QueryBuilder
    """
    qb = QueryBuilder('')
    return qb.select(*columns)


def table(name: str) -> QueryBuilder:
    """
    Cria um QueryBuilder para uma tabela.
    
    Args:
        name: Nome da tabela
        
    Returns:
        QueryBuilder
    """
    return QueryBuilder(name)
