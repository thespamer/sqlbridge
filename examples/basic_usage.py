"""
Exemplo básico de uso do SQLBridge.
"""

import sqlite3
from sqlbridge import SQLBridge


def main():
    """Demonstra uso básico do SQLBridge."""
    
    print("=" * 60)
    print("SQLBridge - Exemplo Básico")
    print("=" * 60)
    
    # Conectar ao SQLite (pode ser qualquer banco)
    conn = sqlite3.connect(':memory:')
    
    # Criar instância do SQLBridge
    # O dialeto é detectado automaticamente
    bridge = SQLBridge(conn, debug=True)
    
    print(f"\n✓ Dialeto detectado: {bridge.get_dialect_name()}")
    
    # Criar tabela usando SQL padrão
    print("\n1. Criando tabela com SQL padrão...")
    sql_create = """
        CREATE TABLE users (
            id INTEGER AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(255) UNIQUE,
            is_active BOOLEAN DEFAULT TRUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """
    
    bridge.execute(sql_create)
    print("✓ Tabela 'users' criada com sucesso!")
    
    # Inserir dados
    print("\n2. Inserindo dados...")
    bridge.execute(
        "INSERT INTO users (name, email, is_active) VALUES (?, ?, ?)",
        ('João Silva', 'joao@example.com', True)
    )
    bridge.execute(
        "INSERT INTO users (name, email, is_active) VALUES (?, ?, ?)",
        ('Maria Santos', 'maria@example.com', True)
    )
    bridge.execute(
        "INSERT INTO users (name, email, is_active) VALUES (?, ?, ?)",
        ('Pedro Costa', 'pedro@example.com', False)
    )
    print("✓ 3 usuários inseridos!")
    
    # Consultar dados
    print("\n3. Consultando dados...")
    users = bridge.query("SELECT * FROM users ORDER BY id")
    
    print(f"\nTotal de usuários: {len(users)}")
    for user in users:
        print(f"  - ID: {user[0]}, Nome: {user[1]}, Email: {user[2]}, Ativo: {user[3]}")
    
    # Consultar com LIMIT
    print("\n4. Consultando com LIMIT...")
    sql_limit = "SELECT * FROM users WHERE is_active = 1 ORDER BY id LIMIT 2"
    active_users = bridge.query(sql_limit)
    
    print(f"Usuários ativos (limite 2): {len(active_users)}")
    for user in active_users:
        print(f"  - {user[1]} ({user[2]})")
    
    # Usar query_one
    print("\n5. Buscando um único usuário...")
    user = bridge.query_one("SELECT * FROM users WHERE email = ?", ('joao@example.com',))
    if user:
        print(f"✓ Usuário encontrado: {user[1]}")
    
    # Fechar conexão
    bridge.close()
    print("\n" + "=" * 60)
    print("Exemplo concluído com sucesso!")
    print("=" * 60)


if __name__ == "__main__":
    main()
