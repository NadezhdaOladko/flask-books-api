import sqlite3


# Testing /authors/ POST
def test_create_author(client, app):
    response = client.post(
        '/authors/',
        json={
            'first_name': 'Test',
            'last_name': 'Author'
        }
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT count(*) 
                    FROM authors
                    WHERE first_name = ?
                      AND last_name = ?;
            """, ('Test', 'Author')
        )
        author_added = cursor.fetchone()[0]

    assert response.status_code == 201
    assert author_added == 1
    assert response.json['first_name'] == 'Test'
    assert response.json['last_name'] == 'Author'


def test_create_author_with_empty_json(client):
    response = client.post('/authors/', json={})

    assert response.status_code == 400


def test_create_existing_author(client, app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM authors")
        before = cursor.fetchone()[0]

    response = client.post(
        '/authors/',
        json={
            'first_name': 'Leo',
            'last_name': 'Tolstoy'
        }
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM authors")
        after = cursor.fetchone()[0]

    assert response.status_code == 409
    assert before == after


def test_create_author_without_first_name(client):
    response = client.post(
        '/authors/',
        json={'last_name': 'Author'}
    )

    assert response.status_code == 400


def test_create_author_without_last_name(client):
    response = client.post(
        '/authors/',
        json={'first_name': 'Test'}
    )

    assert response.status_code == 400


# Testing /authors/<author_id> GET
def test_get_books_by_author_id(client):
    response = client.get('/authors/1')

    assert response.status_code == 200
    assert isinstance(response.json, list)
    assert response.json[0]['author']['author_id'] == 1


def test_get_books_by_nonexistent_author_id(client):
    response = client.get('/authors/99999')

    assert response.status_code == 404


# Testing /authors/<author_id> DELETE
def test_delete_author_by_id(client, app):
    response = client.delete('/authors/1')

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM authors WHERE author_id = ?", (1,))
        result = cursor.fetchone()[0]

    assert response.status_code == 204
    assert result == 0


def test_delete_nonexistent_author(client):
    response = client.delete('/authors/99999')

    assert response.status_code == 404


def test_delete_author_deletes_books(client, app):
    response = client.delete('/authors/1')

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """SELECT COUNT(*)
                    FROM books
                    WHERE author_id = ?;
            """, (1,)
        )
        books_after = cursor.fetchone()[0]

    assert response.status_code == 204
    assert books_after == 0
