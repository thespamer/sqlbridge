"""
Exemplo de uso real do SQLBridge - Sistema de Blog Simples.

Este exemplo demonstra como usar SQLBridge em uma aplicação real,
com múltiplas tabelas, relacionamentos e operações CRUD completas.
"""

import sqlite3
from datetime import datetime
from sqlbridge import SQLBridge


class BlogDatabase:
    """Gerenciador de banco de dados para um blog."""
    
    def __init__(self, db_path=':memory:'):
        """
        Inicializa o banco de dados.
        
        Args:
            db_path: Caminho do banco SQLite (padrão: memória)
        """
        self.conn = sqlite3.connect(db_path)
        self.bridge = SQLBridge(self.conn)
        self._create_schema()
    
    def _create_schema(self):
        """Cria o schema do banco de dados."""
        print("📦 Criando schema do banco de dados...")
        
        # Usar execute_script para criar múltiplas tabelas
        self.bridge.execute_script("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                is_active BOOLEAN DEFAULT TRUE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER AUTO_INCREMENT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                title VARCHAR(200) NOT NULL,
                content TEXT NOT NULL,
                published BOOLEAN DEFAULT FALSE,
                views INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER AUTO_INCREMENT PRIMARY KEY,
                post_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50) UNIQUE NOT NULL
            );
            
            CREATE TABLE IF NOT EXISTS post_tags (
                post_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                PRIMARY KEY (post_id, tag_id)
            );
        """)
        
        print("✅ Schema criado com sucesso!\n")
    
    def create_user(self, username, email, password_hash):
        """Cria um novo usuário."""
        self.bridge.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash)
        )
        user = self.bridge.query_one(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        return user
    
    def create_post(self, user_id, title, content, published=False):
        """Cria um novo post."""
        self.bridge.execute(
            "INSERT INTO posts (user_id, title, content, published) VALUES (?, ?, ?, ?)",
            (user_id, title, content, published)
        )
        post = self.bridge.query_one(
            "SELECT * FROM posts WHERE user_id = ? AND title = ?",
            (user_id, title)
        )
        return post
    
    def add_comment(self, post_id, user_id, content):
        """Adiciona um comentário a um post."""
        self.bridge.execute(
            "INSERT INTO comments (post_id, user_id, content) VALUES (?, ?, ?)",
            (post_id, user_id, content)
        )
    
    def get_post_with_comments(self, post_id):
        """Retorna um post com seus comentários usando CTE."""
        query = """
            WITH post_info AS (
                SELECT 
                    p.id,
                    p.title,
                    p.content,
                    p.views,
                    u.username as author
                FROM posts p
                JOIN users u ON p.user_id = u.id
                WHERE p.id = ?
            )
            SELECT 
                pi.*,
                c.content as comment,
                cu.username as commenter
            FROM post_info pi
            LEFT JOIN comments c ON pi.id = c.post_id
            LEFT JOIN users cu ON c.user_id = cu.id
        """
        
        return self.bridge.query(query, (post_id,))
    
    def get_top_posts(self, limit=10):
        """Retorna os posts mais visualizados usando Window Functions."""
        query = """
            SELECT 
                p.id,
                p.title,
                p.views,
                u.username as author,
                COUNT(c.id) as comment_count,
                ROW_NUMBER() OVER (ORDER BY p.views DESC) as rank
            FROM posts p
            JOIN users u ON p.user_id = u.id
            LEFT JOIN comments c ON p.id = c.post_id
            WHERE p.published = 1
            GROUP BY p.id, p.title, p.views, u.username
            ORDER BY p.views DESC
            LIMIT ?
        """
        
        return self.bridge.query(query, (limit,))
    
    def get_user_stats(self):
        """Retorna estatísticas de usuários usando Window Functions."""
        query = """
            SELECT 
                u.username,
                COUNT(DISTINCT p.id) as post_count,
                COUNT(DISTINCT c.id) as comment_count,
                SUM(p.views) as total_views,
                AVG(p.views) OVER (PARTITION BY u.id) as avg_views_per_post,
                RANK() OVER (ORDER BY COUNT(DISTINCT p.id) DESC) as author_rank
            FROM users u
            LEFT JOIN posts p ON u.id = p.user_id
            LEFT JOIN comments c ON u.id = c.user_id
            GROUP BY u.id, u.username
            ORDER BY post_count DESC
        """
        
        return self.bridge.query(query)
    
    def close(self):
        """Fecha a conexão com o banco."""
        self.bridge.close()


def main():
    """Demonstra o uso do BlogDatabase."""
    print("\n" + "=" * 70)
    print("  SQLBridge - Exemplo de Uso Real: Sistema de Blog")
    print("=" * 70 + "\n")
    
    # Criar banco de dados
    db = BlogDatabase()
    
    # 1. Criar usuários
    print("👥 Criando usuários...")
    alice = db.create_user('alice', 'alice@blog.com', 'hash123')
    bob = db.create_user('bob', 'bob@blog.com', 'hash456')
    carol = db.create_user('carol', 'carol@blog.com', 'hash789')
    print(f"  ✓ Criados: alice (ID: {alice[0]}), bob (ID: {bob[0]}), carol (ID: {carol[0]})\n")
    
    # 2. Criar posts
    print("📝 Criando posts...")
    post1 = db.create_post(
        alice[0],
        'Introdução ao SQLBridge',
        'SQLBridge é uma biblioteca incrível para abstração SQL...',
        published=True
    )
    post2 = db.create_post(
        alice[0],
        'CTEs e Window Functions',
        'Aprenda a usar CTEs e Window Functions com SQLBridge...',
        published=True
    )
    post3 = db.create_post(
        bob[0],
        'Migrando de MySQL para PostgreSQL',
        'Veja como é fácil migrar entre bancos com SQLBridge...',
        published=True
    )
    print(f"  ✓ Criados 3 posts\n")
    
    # 3. Simular visualizações
    print("👀 Simulando visualizações...")
    db.bridge.execute("UPDATE posts SET views = ? WHERE id = ?", (150, post1[0]))
    db.bridge.execute("UPDATE posts SET views = ? WHERE id = ?", (89, post2[0]))
    db.bridge.execute("UPDATE posts SET views = ? WHERE id = ?", (203, post3[0]))
    print("  ✓ Visualizações atualizadas\n")
    
    # 4. Adicionar comentários
    print("💬 Adicionando comentários...")
    db.add_comment(post1[0], bob[0], 'Ótimo artigo!')
    db.add_comment(post1[0], carol[0], 'Muito útil, obrigada!')
    db.add_comment(post3[0], alice[0], 'Excelente tutorial!')
    print("  ✓ Comentários adicionados\n")
    
    # 5. Consultar post com comentários (usando CTE)
    print("📊 Consultando post com comentários (usando CTE)...")
    post_with_comments = db.get_post_with_comments(post1[0])
    print(f"  Post: {post_with_comments[0][1]}")
    print(f"  Autor: {post_with_comments[0][4]}")
    print(f"  Comentários:")
    for row in post_with_comments:
        if row[5]:  # Se tem comentário
            print(f"    - {row[6]}: {row[5]}")
    print()
    
    # 6. Top posts (usando Window Functions)
    print("🏆 Top Posts (usando Window Functions)...")
    top_posts = db.get_top_posts(3)
    print(f"  {'Rank':<6} {'Título':<35} {'Views':<8} {'Autor':<10} {'Comentários'}")
    print("  " + "-" * 70)
    for post in top_posts:
        print(f"  #{post[5]:<5} {post[1]:<35} {post[2]:<8} {post[3]:<10} {post[4]}")
    print()
    
    # 7. Estatísticas de usuários (usando Window Functions)
    print("📈 Estatísticas de Usuários (usando Window Functions)...")
    stats = db.get_user_stats()
    print(f"  {'Usuário':<10} {'Posts':<7} {'Comentários':<12} {'Views Totais':<13} {'Rank'}")
    print("  " + "-" * 70)
    for stat in stats:
        print(f"  {stat[0]:<10} {stat[1]:<7} {stat[2]:<12} {int(stat[3] or 0):<13} #{int(stat[5])}")
    print()
    
    # 8. Demonstrar tradução
    print("🔄 Demonstrando tradução SQL...")
    sql = "SELECT * FROM posts WHERE published = TRUE LIMIT 10"
    translated = db.bridge.translate(sql)
    print(f"  Original:  {sql}")
    print(f"  Traduzido: {translated}")
    print()
    
    # Fechar conexão
    db.close()
    
    print("=" * 70)
    print("  ✅ Exemplo concluído com sucesso!")
    print("=" * 70)
    print("\n💡 Este mesmo código funcionaria em MySQL, PostgreSQL, Oracle, etc.")
    print("   SQLBridge traduz automaticamente para cada banco!\n")


if __name__ == "__main__":
    main()
