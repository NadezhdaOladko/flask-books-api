import sqlite3

from models.init_db import init_db, BOOKS


def test_create_tables(app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name IN (?, ?);
            """,
            ('books', 'authors')
        )
        tables = {row[0] for row in cursor.fetchall()}

        assert tables == {'books', 'authors'}


def test_init_db_adds_initial_records(app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books ORDER BY book_id")
        content_books = cursor.fetchall()

        cursor.execute("SELECT * FROM authors ORDER BY author_id")
        content_authors = cursor.fetchall()

    assert len(content_books) == 3
    assert content_books[0][1] == 'The Lord of the Rings'
    assert content_books[1][1] == 'Moby-Dick; or, The Whale'
    assert content_books[2][1] == 'War and Peace'

    assert len(content_authors) == 3
    assert content_authors[0][2] == 'Tolkien'
    assert content_authors[1][2] == 'Melville'
    assert content_authors[2][2] == 'Tolstoy'


def test_init_db_twice(app):
    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM books;")
        before_books = cursor.fetchone()[0]

        cursor.execute("SELECT count(*) FROM authors;")
        before_authors = cursor.fetchone()[0]

    init_db(
        initial_records=BOOKS,
        database_name=app.config['DATABASE']
    )

    with sqlite3.connect(app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT count(*) FROM books;")
        after_books = cursor.fetchone()[0]

        cursor.execute("SELECT count(*) FROM authors;")
        after_authors = cursor.fetchone()[0]

    assert before_books == after_books
    assert before_authors == after_authors
