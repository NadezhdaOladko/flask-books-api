import sqlite3

from models import DATABASE_NAME
from models_books import Book, get_book_obj_from_row


def get_author_by_id(author_id: int) -> dict | None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT author_id, first_name, last_name, middle_name
            FROM authors
            WHERE author_id = ?;
            """,
            (author_id,)
        )
        author = cursor.fetchone()

        if author is not None:
            return {
                'author_id': author[0],
                'first_name': author[1],
                'last_name': author[2],
                'middle_name': author[3]
            }

        return None


def add_author(author: dict) -> dict:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO authors (first_name, last_name, middle_name)
            VALUES (?, ?, ?);
            """,
            (
                author['first_name'],
                author['last_name'],
                author.get('middle_name')
            )
        )
        author['author_id'] = cursor.lastrowid
        return author


def get_books_by_author_id(author_id: int) -> list[Book]:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                books.book_id,
                books.title,
                authors.author_id,
                authors.first_name,
                authors.last_name,
                authors.middle_name
            FROM books
            JOIN authors
                ON books.author_id = authors.author_id
            WHERE authors.author_id = ?;
            """,
            (author_id,)
        )
        books = cursor.fetchall()
        return [get_book_obj_from_row(row) for row in books]


def delete_author_by_id(author_id: int) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        conn.execute('PRAGMA foreign_keys = ON')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM authors WHERE author_id = ?;', (author_id,))