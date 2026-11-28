import sqlite3


# Testing /books/ GET:
def test_get_books(client):
    response = client.get('/books/')

    assert response.status_code == 200
    assert isinstance(response.json, list)

    assert 'book_id' in response.json[0]
    assert 'title' in response.json[0]
    assert 'author' in response.json[0]

    assert 'first_name' in response.json[0]['author']
    assert 'last_name' in response.json[0]['author']
    assert 'middle_name' in response.json[0]['author']


# Testing /books/ POST:
def test_create_book_with_author_id(client, app):
    response = client.post(
        '/books/',
        json={
            'title': 'Test Book',
            'author_id': 1
        }
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) FROM books WHERE title = ? AND author_id = ?',
            ('Test Book', 1)
        )
        result = cursor.fetchone()[0]

    assert response.status_code == 201
    assert result == 1


def test_create_book_with_author(client, app):
    response = client.post(
        '/books/',
        json={
            'title': 'Test Book',
            'author': {
                'first_name': 'Test',
                'last_name': 'Author'
            }
        }
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT count(*)
            FROM authors
            WHERE first_name = ?
              AND last_name = ?; 
            """, ('Test', 'Author')
        )
        author_added = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT count(*)
            FROM books
            WHERE title = ?;
        """, ('Test Book',)
        )
        book_added = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM books
            JOIN authors ON books.author_id = authors.author_id
            WHERE books.title = ?
              AND authors.first_name = ?
              AND authors.last_name = ?;
            """, ('Test Book', 'Test', 'Author')
        )
        book_join_author = cursor.fetchone()[0]

    assert response.status_code == 201
    assert author_added == 1
    assert book_added == 1
    assert book_join_author == 1


def test_create_book_with_existing_author(client, app):
    response = client.post(
        '/books/',
        json={
            'title': 'Test Book',
            'author': {
                'first_name': 'J.R.R.',
                'last_name': 'Tolkien'
            }
        }
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
    """
            SELECT COUNT(*)
            FROM authors
            WHERE first_name = ?
              AND last_name = ?
              AND middle_name IS NULL;
        """, ('J.R.R.', 'Tolkien')
        )
        author_single = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM books
            JOIN authors ON books.author_id = authors.author_id
            WHERE books.title = ?
              AND authors.first_name = ?
              AND authors.last_name = ?
              AND authors.middle_name IS NULL;
            """,
            ('Test Book', 'J.R.R.', 'Tolkien')
        )
        book_created = cursor.fetchone()[0]

    assert response.status_code == 201
    assert author_single == 1
    assert book_created == 1


def test_empty_json(client):
    response = client.post('/books/', json={})

    assert response.status_code == 400


def test_no_author(client):
    response = client.post(
        '/books/',
        json={
            'title': 'Test Book'
        }
    )

    assert response.status_code == 400


def test_author_and_authorid(client):
    response = client.post(
        '/books/',
        json={
            'title': 'Test Book',
            'author_id': 1,
            'author': {
                'first_name': 'J.R.R.',
                'last_name': 'Tolkien'
            }
        }
    )

    assert response.status_code == 400


def test_no_existing_author(client, app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books")
        before = cursor.fetchone()[0]

    response = client.post(
        '/books/',
        json={
            'title': 'Test Book',
            'author_id': 99999
        }
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books")
        after = cursor.fetchone()[0]

    assert response.status_code == 404
    assert before == after


def test_create_existing_book(client, app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books")
        before = cursor.fetchone()[0]

    response = client.post(
        '/books/',
        json={
            'title': 'The Lord of the Rings',
            'author_id': 1
        }
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books")
        after = cursor.fetchone()[0]

    assert response.status_code == 409
    assert before == after


# Testing /books/<book_id> GET
def test_get_book_by_id(client):
    response = client.get('/books/1')

    assert response.status_code == 200

    assert 'book_id' in response.json
    assert 'title' in response.json
    assert 'author' in response.json

    assert 'first_name' in response.json['author']
    assert 'last_name' in response.json['author']
    assert 'middle_name' in response.json['author']

    assert response.json['book_id'] == 1


def test_get_nonexistent_book(client):
    response = client.get('/books/99999')

    assert response.status_code == 404


# Testing /books/<book_id> PATCH
def test_update_book_by_id(client, app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT title FROM books WHERE book_id = ?", (1,))
        old_title = cursor.fetchone()[0]

        cursor.execute("SELECT author_id FROM books WHERE book_id = ?", (1,))
        old_author_id = cursor.fetchone()[0]

    response = client.patch(
        '/books/1',
        json={'title': 'Test Book'}
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT title FROM books WHERE book_id = ?", (1,))
        new_title = cursor.fetchone()[0]

        cursor.execute("SELECT author_id FROM books WHERE book_id = ?", (1,))
        new_author_id = cursor.fetchone()[0]

    assert response.status_code == 204
    assert old_title != new_title
    assert new_title == 'Test Book'
    assert old_author_id == new_author_id


def test_update_book_with_existing_title(client, app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT author_id
            FROM books
            WHERE book_id = ?
            """, (1,)
        )
        author_id = cursor.fetchone()[0]

        cursor.execute(
            """
            INSERT INTO books (title, author_id)
            VALUES (?, ?);
            """,
            ('Another Book', author_id)
        )

    response = client.patch(
        '/books/1',
        json={'title': 'Another Book'}
    )

    assert response.status_code == 409

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT title FROM books WHERE book_id = ?",
            (1,)
        )
        title = cursor.fetchone()[0]

    assert title == 'The Lord of the Rings'


def test_update_book_with_nonexistent_id(client):
    response = client.patch(
        '/books/99999',
        json={
            'title': 'Test Book'
        }
    )

    assert response.status_code == 404


def test_update_book_with_empty_json(client):
    response = client.patch('/books/1', json={})

    assert response.status_code == 400


# Testing /books/<book_id> DELETE
def test_delete_book_by_id(client, app):
    response = client.delete('/books/1')

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books WHERE book_id = ?", (1,))
        result = cursor.fetchone()[0]

    assert response.status_code == 204
    assert result == 0


def test_delete_nonexistent_book(client):
    response = client.delete('/books/99999')

    assert response.status_code == 404


def test_delete_book_does_not_delete_author(client, app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT author_id FROM books WHERE book_id = ?",(1,))
        author_id = cursor.fetchone()[0]

    response = client.delete('/books/1')

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM authors WHERE author_id = ?",(author_id,))
        result = cursor.fetchone()[0]

    assert response.status_code == 204
    assert result == 1