import sqlite3
from flask import current_app
from dataclasses import dataclass

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.books import Book


@dataclass
class Author:
    first_name: str
    last_name: str
    middle_name: str | None = None
    author_id: int | None = None


def get_author_obj_from_row(row: tuple) -> Author:
    return Author(
        author_id=row[0],
        first_name=row[1],
        last_name=row[2],
        middle_name=row[3]
    )


def get_author_by_id(author_id: int) -> Author | None:
    with sqlite3.connect(current_app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT author_id, first_name, last_name, middle_name
            FROM authors
            WHERE author_id = ?;
            """,
            (author_id,)
        )
        row = cursor.fetchone()

        if row is not None:
            return get_author_obj_from_row(row)

        return None


def get_author_by_name(author: Author) -> Author | None:
    with sqlite3.connect(current_app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT author_id, first_name, last_name, middle_name
            FROM authors
            WHERE first_name = ?
                AND last_name = ?
                AND middle_name IS ?;
            """, (author.first_name, author.last_name, author.middle_name)
        )
        author_exists = cursor.fetchone()

        if author_exists is not None:
            return Author(
                author_id=author_exists[0],
                first_name=author_exists[1],
                last_name=author_exists[2],
                middle_name=author_exists[3]
            )

        return None


def add_author(author: Author) -> Author:
    with sqlite3.connect(current_app.config['DATABASE']) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO authors (first_name, last_name, middle_name)
            VALUES (?, ?, ?);
            """,
            (
                author.first_name,
                author.last_name,
                author.middle_name
            )
        )
        author.author_id = cursor.lastrowid
        return author


def get_books_by_author_id(author_id: int) -> list[Book]:
    from models.books import get_book_obj_from_row

    with sqlite3.connect(current_app.config['DATABASE']) as conn:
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
        rows = cursor.fetchall()
        return [get_book_obj_from_row(row) for row in rows]


def delete_author_by_id(author_id: int) -> None:
    with sqlite3.connect(current_app.config['DATABASE']) as conn:
        conn.execute('PRAGMA foreign_keys = ON')
        cursor = conn.cursor()
        cursor.execute(
            'DELETE FROM authors WHERE author_id = ?;',
            (author_id,)
        )