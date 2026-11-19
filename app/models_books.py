import sqlite3
from dataclasses import dataclass
from typing import Optional, Union

from models import DATABASE_NAME


@dataclass
class Book:
    title: str
    author: dict
    id: Optional[int] = None

    def __getitem__(self, item: str) -> Union[int, str, dict]:
        return getattr(self, item)


def get_book_obj_from_row(row) -> Book:
    return Book(
        id=row[0],
        title=row[1],
        author={
            'author_id': row[2],
            'first_name': row[3],
            'last_name': row[4],
            'middle_name': row[5],
        }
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
        all_books = cursor.fetchall()
        return [get_book_obj_from_row(row) for row in all_books]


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
        book.id = cursor.lastrowid

        return book


def get_book_by_id(book_id: int) -> Optional[Book]:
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
        book = cursor.fetchone()
        if book is not None:
            return get_book_obj_from_row(book)
        return None


def update_book_by_id(book: Book, author_id: int) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('PRAGMA foreign_keys = ON')

        cursor.execute(
            """
            UPDATE books
            SET title = ?, author_id = ?
            WHERE book_id = ?;
            """,
            (book.title, author_id, book.id)
        )


def delete_book_by_id(book_id: int) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            f"""
            DELETE FROM books
            WHERE book_id = ?
            """,
            (book_id,)
        )


def get_book_by_title(book_title: str) -> Optional[Book]:
    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            f"""
            SELECT * FROM books WHERE title = ?;
            """,
            (book_title,)
        )
        book = cursor.fetchone()
        if book:
            return get_book_obj_from_row(book)



