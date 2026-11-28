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

        book_titles = [row[1] for row in content_books]
        author_last_names = [row[2] for row in content_authors]

    assert book_titles == [
        'The Lord of the Rings',
        'Moby-Dick; or, The Whale',
        'War and Peace'
    ]

    assert author_last_names == ['Tolkien', 'Melville', 'Tolstoy']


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
