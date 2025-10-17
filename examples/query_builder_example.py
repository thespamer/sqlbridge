"""
Exemplo de uso do Query Builder Fluente do SQLBridge.

O Query Builder permite construir queries SQL de forma programática,
mantendo a tradução automática para diferentes bancos de dados.
"""

import sqlite3
from sqlbridge import SQLBridge, QueryBuilder, table


def setup_database():
    """Cria banco de dados de exemplo."""
    conn = sqlite3.connect(':memory:')
    bridge = SQLBridge(conn)
    
    # Criar tabelas
    bridge.execute_script("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            age INTEGER,
            city TEXT,
            is_active INTEGER DEFAULT 1
        );
        
        CREATE TABLE posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            content TEXT,
            views INTEGER DEFAULT 0,
            created_at TEXT
        );
        
        CREATE TABLE comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER,
            user_id INTEGER,
            content TEXT
        );
    """)
    
    # Inserir dados de exemplo
    users_data = [
        (1, 'Alice', 'alice@example.com', 28, 'São Paulo', 1),
        (2, 'Bob', 'bob@example.com', 35, 'Rio de Janeiro', 1),
        (3, 'Carol', 'carol@example.com', 22, 'São Paulo', 1),
        (4, 'David', 'david@example.com', 45, 'Brasília', 0),
    ]
    
    for user in users_data:
        bridge.execute(
            "INSERT INTO users (id, name, email, age, city, is_active) VALUES (?, ?, ?, ?, ?, ?)",
            user
        )
    
    posts_data = [
        (1, 1, 'Introdução ao SQLBridge', 'SQLBridge é incrível...', 150, '2024-01-01'),
        (2, 1, 'Query Builder', 'Aprenda a usar o Query Builder...', 89, '2024-01-02'),
        (3, 2, 'Python Tips', 'Dicas de Python...', 203, '2024-01-03'),
        (4, 3, 'SQL Avançado', 'Técnicas avançadas...', 45, '2024-01-04'),
    ]
    
    for post in posts_data:
        bridge.execute(
            "INSERT INTO posts (id, user_id, title, content, views, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            post
        )
    
    return bridge


def example_basic_select():
    """Exemplo 1: SELECT básico."""
    print("\n" + "="*70)
    print("  Exemplo 1: SELECT Básico")
    print("="*70)
    
    bridge = setup_database()
    
    # Construir query
    query = (QueryBuilder('users')
        .select('id', 'name', 'email')
        .where('age', '>', 25)
        .order_by('name', 'ASC')
        .limit(10))
    
    print(f"\nQuery construída:")
    print(f"  {query.build()}")
    print(f"\nParâmetros: {query.get_params()}")
    
    # Executar
    results = bridge.execute_builder(query)
    
    print(f"\nResultados:")
    for row in results:
        print(f"  {row}")
    
    bridge.close()


def example_complex_where():
    """Exemplo 2: WHERE complexo."""
    print("\n" + "="*70)
    print("  Exemplo 2: WHERE Complexo")
    print("="*70)
    
    bridge = setup_database()
    
    # Múltiplas condições WHERE
    query = (QueryBuilder('users')
        .select('name', 'age', 'city')
        .where('age', '>=', 25)
        .where('city', '=', 'São Paulo')
        .where('is_active', '=', 1))
    
    print(f"\nQuery: {query.build()}")
    results = bridge.execute_builder(query)
    
    print(f"\nUsuários de São Paulo com 25+ anos:")
    for row in results:
        print(f"  {row[0]}, {row[1]} anos, {row[2]}")
    
    # WHERE IN
    query2 = (QueryBuilder('users')
        .select('name', 'city')
        .where('city', 'IN', ['São Paulo', 'Rio de Janeiro']))
    
    print(f"\n\nQuery IN: {query2.build()}")
    results2 = bridge.execute_builder(query2)
    
    print(f"\nUsuários de SP ou RJ:")
    for row in results2:
        print(f"  {row[0]} - {row[1]}")
    
    bridge.close()


def example_joins():
    """Exemplo 3: JOINs."""
    print("\n" + "="*70)
    print("  Exemplo 3: JOINs")
    print("="*70)
    
    bridge = setup_database()
    
    # INNER JOIN
    query = (QueryBuilder('posts')
        .select('posts.title', 'posts.views', 'users.name')
        .inner_join('users', 'posts.user_id = users.id')
        .where('posts.views', '>', 100)
        .order_by('posts.views', 'DESC'))
    
    print(f"\nQuery com JOIN:")
    print(f"  {query.build()}")
    
    results = bridge.execute_builder(query)
    
    print(f"\nPosts com mais de 100 views:")
    for row in results:
        print(f"  '{row[0]}' por {row[2]} - {row[1]} views")
    
    bridge.close()


def example_aggregation():
    """Exemplo 4: Agregação (COUNT, AVG, etc.)."""
    print("\n" + "="*70)
    print("  Exemplo 4: Agregação")
    print("="*70)
    
    bridge = setup_database()
    
    # COUNT e GROUP BY
    query = (QueryBuilder('posts')
        .select('user_id', 'COUNT(*) as post_count', 'AVG(views) as avg_views')
        .group_by('user_id')
        .having('COUNT(*) > ?', 1)
        .order_by('post_count', 'DESC'))
    
    print(f"\nQuery de agregação:")
    print(f"  {query.build()}")
    
    results = bridge.execute_builder(query)
    
    print(f"\nEstatísticas por usuário:")
    for row in results:
        print(f"  User {row[0]}: {row[1]} posts, {row[2]:.1f} views médias")
    
    bridge.close()


def example_insert():
    """Exemplo 5: INSERT com Query Builder."""
    print("\n" + "="*70)
    print("  Exemplo 5: INSERT")
    print("="*70)
    
    bridge = setup_database()
    
    # INSERT
    query = (QueryBuilder('users')
        .insert({
            'name': 'Eve',
            'email': 'eve@example.com',
            'age': 30,
            'city': 'Curitiba',
            'is_active': 1
        }))
    
    print(f"\nQuery INSERT:")
    print(f"  {query.build()}")
    print(f"  Params: {query.get_params()}")
    
    bridge.execute_builder(query)
    
    # Verificar inserção
    verify_query = (QueryBuilder('users')
        .select('name', 'email', 'city')
        .where('name', '=', 'Eve'))
    
    results = bridge.execute_builder(verify_query)
    print(f"\nUsuário inserido:")
    print(f"  {results[0]}")
    
    bridge.close()


def example_update():
    """Exemplo 6: UPDATE com Query Builder."""
    print("\n" + "="*70)
    print("  Exemplo 6: UPDATE")
    print("="*70)
    
    bridge = setup_database()
    
    # UPDATE
    query = (QueryBuilder('posts')
        .update({'views': 1000})
        .where('id', '=', 1))
    
    print(f"\nQuery UPDATE:")
    print(f"  {query.build()}")
    
    bridge.execute_builder(query)
    
    # Verificar update
    verify_query = (QueryBuilder('posts')
        .select('title', 'views')
        .where('id', '=', 1))
    
    results = bridge.execute_builder(verify_query)
    print(f"\nPost atualizado:")
    print(f"  {results[0][0]}: {results[0][1]} views")
    
    bridge.close()


def example_delete():
    """Exemplo 7: DELETE com Query Builder."""
    print("\n" + "="*70)
    print("  Exemplo 7: DELETE")
    print("="*70)
    
    bridge = setup_database()
    
    # Contar antes
    count_before = bridge.query("SELECT COUNT(*) FROM users")[0][0]
    print(f"\nUsuários antes: {count_before}")
    
    # DELETE
    query = (QueryBuilder('users')
        .delete()
        .where('is_active', '=', 0))
    
    print(f"\nQuery DELETE:")
    print(f"  {query.build()}")
    
    bridge.execute_builder(query)
    
    # Contar depois
    count_after = bridge.query("SELECT COUNT(*) FROM users")[0][0]
    print(f"Usuários depois: {count_after}")
    print(f"Removidos: {count_before - count_after}")
    
    bridge.close()


def example_method_chaining():
    """Exemplo 8: Encadeamento de métodos."""
    print("\n" + "="*70)
    print("  Exemplo 8: Encadeamento Fluente")
    print("="*70)
    
    bridge = setup_database()
    
    # Query complexa em uma linha
    results = bridge.execute_builder(
        QueryBuilder('users')
            .select('name', 'age', 'city')
            .where('age', '>', 20)
            .where('age', '<', 40)
            .where('is_active', '=', 1)
            .order_by('age', 'DESC')
            .limit(3)
    )
    
    print(f"\nTop 3 usuários ativos entre 20-40 anos:")
    for row in results:
        print(f"  {row[0]}, {row[1]} anos, {row[2]}")
    
    bridge.close()


def example_using_table_helper():
    """Exemplo 9: Usando helper table()."""
    print("\n" + "="*70)
    print("  Exemplo 9: Helper table()")
    print("="*70)
    
    bridge = setup_database()
    
    # Usar helper table()
    query = (table('users')
        .select('name', 'email')
        .where('city', '=', 'São Paulo')
        .limit(5))
    
    print(f"\nQuery usando table():")
    print(f"  {query.build()}")
    
    results = bridge.execute_builder(query)
    
    print(f"\nUsuários de São Paulo:")
    for row in results:
        print(f"  {row[0]} - {row[1]}")
    
    bridge.close()


def main():
    """Executa todos os exemplos."""
    print("\n" + "="*70)
    print("  SQLBridge - Query Builder Fluente")
    print("  Exemplos Práticos")
    print("="*70)
    
    example_basic_select()
    example_complex_where()
    example_joins()
    example_aggregation()
    example_insert()
    example_update()
    example_delete()
    example_method_chaining()
    example_using_table_helper()
    
    print("\n" + "="*70)
    print("  ✅ Todos os exemplos executados com sucesso!")
    print("="*70)
    print("\n💡 O Query Builder gera SQL padrão que é traduzido")
    print("   automaticamente para qualquer banco de dados!\n")


if __name__ == "__main__":
    main()
