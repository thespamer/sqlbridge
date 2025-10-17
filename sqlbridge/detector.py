"""
Detector de dialeto SQL baseado na conexão do banco de dados.
"""

from typing import Any


def detect_dialect(connection: Any) -> str:
    """
    Detecta automaticamente o dialeto SQL baseado na conexão.
    
    Args:
        connection: Conexão DB-API 2.0
        
    Returns:
        Nome do dialeto: 'mysql', 'postgresql', 'oracle', 'sqlserver', 'db2', 'informix', 'sqlite'
        
    Raises:
        ValueError: Se o banco de dados não for suportado
    """
    # Obter nome do módulo da conexão
    module_name = type(connection).__module__.lower()
    class_name = type(connection).__name__.lower()
    
    # Detectar por módulo
    if "psycopg" in module_name or "postgresql" in module_name:
        return "postgresql"
    
    if "mysql" in module_name or "pymysql" in module_name or "mysqldb" in module_name:
        return "mysql"
    
    if "cx_oracle" in module_name or "oracledb" in module_name:
        return "oracle"
    
    if "pyodbc" in module_name or "pymssql" in module_name:
        # Para pyodbc, tentar detectar SQL Server
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT @@VERSION")
            version = cursor.fetchone()[0].lower()
            cursor.close()
            
            if "microsoft" in version or "sql server" in version:
                return "sqlserver"
            if "db2" in version:
                return "db2"
            if "informix" in version:
                return "informix"
        except:
            # Se falhar, assumir SQL Server (mais comum com pyodbc)
            return "sqlserver"
    
    if "sqlite" in module_name or "sqlite3" in module_name:
        return "sqlite"
    
    if "ibm_db" in module_name or "db2" in module_name:
        return "db2"
    
    if "informix" in module_name:
        return "informix"
    
    # Tentar detectar por atributos da conexão
    if hasattr(connection, "server_version"):
        # PostgreSQL
        return "postgresql"
    
    if hasattr(connection, "get_server_info"):
        # MySQL
        return "mysql"
    
    # Fallback: tentar executar queries específicas
    try:
        cursor = connection.cursor()
        
        # Tentar PostgreSQL
        try:
            cursor.execute("SELECT version()")
            version = cursor.fetchone()[0].lower()
            if "postgresql" in version:
                cursor.close()
                return "postgresql"
        except:
            pass
        
        # Tentar MySQL
        try:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()[0].lower()
            if "mysql" in version or "mariadb" in version:
                cursor.close()
                return "mysql"
        except:
            pass
        
        cursor.close()
    except:
        pass
    
    raise ValueError(
        f"Não foi possível detectar o dialeto SQL da conexão. "
        f"Módulo: {module_name}, Classe: {class_name}. "
        f"Por favor, especifique o dialeto manualmente."
    )


def get_database_version(connection: Any) -> str:
    """
    Obtém a versão do banco de dados.
    
    Args:
        connection: Conexão DB-API 2.0
        
    Returns:
        String com a versão do banco
    """
    dialect = detect_dialect(connection)
    cursor = connection.cursor()
    
    try:
        if dialect == "postgresql":
            cursor.execute("SELECT version()")
        elif dialect == "mysql":
            cursor.execute("SELECT VERSION()")
        elif dialect == "oracle":
            cursor.execute("SELECT * FROM v$version WHERE banner LIKE 'Oracle%'")
        elif dialect == "sqlserver":
            cursor.execute("SELECT @@VERSION")
        elif dialect == "db2":
            cursor.execute("SELECT service_level FROM TABLE(sysproc.env_get_inst_info())")
        elif dialect == "sqlite":
            cursor.execute("SELECT sqlite_version()")
        else:
            return "Unknown"
        
        result = cursor.fetchone()
        return result[0] if result else "Unknown"
    except:
        return "Unknown"
    finally:
        cursor.close()
