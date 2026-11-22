import sqlite3
from dataclasses import dataclass

from models.init_db import DATABASE_NAME
from models.authors import Author, get_author_obj_from_row


@dataclass
class Book:
    title: str
    author: Author
    book_id: int | None = None


def get_book_obj_from_row(row: tuple) -> Book:
    return Book(
        book_id=row[0],
        title=row[1],
        author=get_author_obj_from_row(row[2:6])
    )


def get_all_books() -> list[Book]:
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
                ON books.author_id = authors.author_id;
            """
        )
        rows = cursor.fetchall()

        return [get_book_obj_from_row(row) for row in rows]


def add_book(book: Book, author_id: int) -> Book:
    with sqlite3.connect(DATABASE_NAME) as conn:
        conn.execute('PRAGMA foreign_keys = ON')
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO books (title, author_id)
            VALUES (?, ?);
            """,
            (book.title, author_id)
        )
        book.book_id = cursor.lastrowid

        return book


def get_book_by_id(book_id: int) -> Book | None:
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
            WHERE books.book_id = ?;
            """,
            (book_id,)
        )
        row = cursor.fetchone()

        if row is not None:
            return get_book_obj_from_row(row)

        return None


def update_book_by_id(book: Book, author_id: int) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        conn.execute('PRAGMA foreign_keys = ON')
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE books
            SET title = ?, author_id = ?
            WHERE book_id = ?;
            """,
            (book.title, author_id, book.book_id)
        )


def delete_book_by_id(book_id: int) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            DELETE FROM books
            WHERE book_id = ?;
            """,
            (book_id,)
        )


def get_book_by_title(book_title: str) -> Book | None:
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
            WHERE books.title = ?;
            """,
            (book_title,)
        )
        row = cursor.fetchone()

        if row is not None:
            return get_book_obj_from_row(row)

        return None