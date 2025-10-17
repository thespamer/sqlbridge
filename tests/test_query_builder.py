"""
Testes para o Query Builder.
"""

import pytest
from sqlbridge.query_builder import QueryBuilder, table, select, JoinType


class TestQueryBuilderSelect:
    """Testes para SELECT."""
    
    def test_simple_select(self):
        query = QueryBuilder('users').select('id', 'name')
        assert query.build() == "SELECT id, name FROM users"
    
    def test_select_all(self):
        query = QueryBuilder('users')
        assert query.build() == "SELECT * FROM users"
    
    def test_select_distinct(self):
        query = QueryBuilder('users').select('city').distinct()
        assert query.build() == "SELECT DISTINCT city FROM users"
    
    def test_select_with_where(self):
        query = QueryBuilder('users').select('name').where('age', '>', 18)
        assert query.build() == "SELECT name FROM users WHERE age > ?"
        assert query.get_params() == [18]
    
    def test_multiple_where(self):
        query = (QueryBuilder('users')
            .select('name')
            .where('age', '>', 18)
            .where('city', '=', 'SP'))
        assert query.build() == "SELECT name FROM users WHERE age > ? AND city = ?"
        assert query.get_params() == [18, 'SP']
    
    def test_where_in(self):
        query = QueryBuilder('users').where('id', 'IN', [1, 2, 3])
        assert query.build() == "SELECT * FROM users WHERE id IN (?, ?, ?)"
        assert query.get_params() == [1, 2, 3]
    
    def test_where_between(self):
        query = QueryBuilder('users').where('age', 'BETWEEN', [18, 30])
        assert query.build() == "SELECT * FROM users WHERE age BETWEEN ? AND ?"
        assert query.get_params() == [18, 30]
    
    def test_where_is_null(self):
        query = QueryBuilder('users').where('deleted_at', 'IS NULL', None)
        assert query.build() == "SELECT * FROM users WHERE deleted_at IS NULL"
    
    def test_where_is_not_null(self):
        query = QueryBuilder('users').where('email', 'IS NOT NULL', None)
        assert query.build() == "SELECT * FROM users WHERE email IS NOT NULL"
    
    def test_order_by(self):
        query = QueryBuilder('users').order_by('name', 'ASC')
        assert query.build() == "SELECT * FROM users ORDER BY name ASC"
    
    def test_multiple_order_by(self):
        query = (QueryBuilder('users')
            .order_by('age', 'DESC')
            .order_by('name', 'ASC'))
        assert query.build() == "SELECT * FROM users ORDER BY age DESC, name ASC"
    
    def test_limit(self):
        query = QueryBuilder('users').limit(10)
        assert query.build() == "SELECT * FROM users LIMIT 10"
    
    def test_limit_offset(self):
        query = QueryBuilder('users').limit(10).offset(20)
        assert query.build() == "SELECT * FROM users LIMIT 10 OFFSET 20"
    
    def test_group_by(self):
        query = QueryBuilder('users').select('city', 'COUNT(*)').group_by('city')
        assert query.build() == "SELECT city, COUNT(*) FROM users GROUP BY city"
    
    def test_having(self):
        query = (QueryBuilder('users')
            .select('city', 'COUNT(*)')
            .group_by('city')
            .having('COUNT(*) > ?', 5))
        assert query.build() == "SELECT city, COUNT(*) FROM users GROUP BY city HAVING COUNT(*) > ?"
        assert query.get_params() == [5]


class TestQueryBuilderJoins:
    """Testes para JOINs."""
    
    def test_inner_join(self):
        query = (QueryBuilder('posts')
            .select('posts.title', 'users.name')
            .inner_join('users', 'posts.user_id = users.id'))
        assert "INNER JOIN users ON posts.user_id = users.id" in query.build()
    
    def test_left_join(self):
        query = (QueryBuilder('posts')
            .left_join('users', 'posts.user_id = users.id'))
        assert "LEFT JOIN users ON posts.user_id = users.id" in query.build()
    
    def test_right_join(self):
        query = (QueryBuilder('posts')
            .right_join('users', 'posts.user_id = users.id'))
        assert "RIGHT JOIN users ON posts.user_id = users.id" in query.build()
    
    def test_multiple_joins(self):
        query = (QueryBuilder('posts')
            .inner_join('users', 'posts.user_id = users.id')
            .left_join('comments', 'posts.id = comments.post_id'))
        sql = query.build()
        assert "INNER JOIN users" in sql
        assert "LEFT JOIN comments" in sql


class TestQueryBuilderInsert:
    """Testes para INSERT."""
    
    def test_insert(self):
        query = QueryBuilder('users').insert({
            'name': 'Alice',
            'email': 'alice@example.com',
            'age': 30
        })
        assert query.build() == "INSERT INTO users (name, email, age) VALUES (?, ?, ?)"
        assert query.get_params() == ['Alice', 'alice@example.com', 30]


class TestQueryBuilderUpdate:
    """Testes para UPDATE."""
    
    def test_update(self):
        query = (QueryBuilder('users')
            .update({'name': 'Bob', 'age': 35})
            .where('id', '=', 1))
        assert query.build() == "UPDATE users SET name = ?, age = ? WHERE id = ?"
        assert query.get_params() == ['Bob', 35, 1]
    
    def test_update_without_where(self):
        query = QueryBuilder('users').update({'is_active': 1})
        assert query.build() == "UPDATE users SET is_active = ?"
        assert query.get_params() == [1]


class TestQueryBuilderDelete:
    """Testes para DELETE."""
    
    def test_delete_with_where(self):
        query = QueryBuilder('users').delete().where('id', '=', 1)
        assert query.build() == "DELETE FROM users WHERE id = ?"
        assert query.get_params() == [1]
    
    def test_delete_without_where(self):
        query = QueryBuilder('users').delete()
        assert query.build() == "DELETE FROM users"


class TestQueryBuilderHelpers:
    """Testes para funções auxiliares."""
    
    def test_table_helper(self):
        query = table('users').select('name')
        assert query.build() == "SELECT name FROM users"
    
    def test_select_helper(self):
        query = select('id', 'name')
        assert query._select_columns == ['id', 'name']


class TestQueryBuilderChaining:
    """Testes para encadeamento de métodos."""
    
    def test_complex_chain(self):
        query = (QueryBuilder('users')
            .select('id', 'name', 'email')
            .where('age', '>', 18)
            .where('city', '=', 'SP')
            .order_by('name', 'ASC')
            .limit(10)
            .offset(5))
        
        sql = query.build()
        assert "SELECT id, name, email" in sql
        assert "FROM users" in sql
        assert "WHERE age > ? AND city = ?" in sql
        assert "ORDER BY name ASC" in sql
        assert "LIMIT 10" in sql
        assert "OFFSET 5" in sql
        assert query.get_params() == [18, 'SP']


class TestQueryBuilderEdgeCases:
    """Testes para casos extremos."""
    
    def test_empty_table_name(self):
        query = QueryBuilder('')
        assert query.table == ''
    
    def test_str_representation(self):
        query = QueryBuilder('users').select('name')
        assert str(query) == query.build()
    
    def test_repr(self):
        query = QueryBuilder('users')
        assert "QueryBuilder" in repr(query)
        assert "users" in repr(query)
