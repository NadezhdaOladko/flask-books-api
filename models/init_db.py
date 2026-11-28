import sqlite3

BOOKS = [
    {
        'title': 'The Lord of the Rings',
        'author': {
            'first_name': 'J.R.R.',
            'last_name': 'Tolkien',
            'middle_name': None
        }
    },
    {
        'title': 'Moby-Dick; or, The Whale',
        'author': {
            'first_name': 'Herman',
            'last_name': 'Melville',
            'middle_name': None
        }
    },
    {
        'title': 'War and Peace',
        'author': {
            'first_name': 'Leo',
            'last_name': 'Tolstoy',
            'middle_name': None
        }
    }
]

DATABASE_NAME = 'books.db'


def _table_exists(cursor: sqlite3.Cursor, table_name: str) -> bool:
    cursor.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table' AND name = ?;
        """,
        (table_name,)
    )

    return cursor.fetchone() is not None


def init_db(initial_records: list[dict], database_name: str = DATABASE_NAME) -> None:
    with sqlite3.connect(database_name) as conn:
        conn.execute('PRAGMA foreign_keys = ON')
        cursor = conn.cursor()

        if not _table_exists(cursor, 'authors'):
            cursor.execute(
                """
                CREATE TABLE authors (
                    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    middle_name TEXT,
                    UNIQUE (first_name, last_name, middle_name)
                );
                """
            )

            cursor.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS unique_author_without_middle_name
                    ON authors (first_name, last_name)
                    WHERE middle_name IS NULL;
                """
            )

            for item in initial_records:
                author = item['author']
                cursor.execute(
                    """
                    INSERT INTO authors (first_name, last_name, middle_name)
                    VALUES (?, ?, ?);
                    """,
                    (
                        author['first_name'],
                        author['last_name'],
                        author['middle_name']
                    )
                )

        if not _table_exists(cursor, 'books'):
            cursor.execute(
                """
                CREATE TABLE books (
                    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author_id INTEGER NOT NULL
                        REFERENCES authors(author_id)
                        ON DELETE CASCADE,
                    UNIQUE (title, author_id)
                );
                """
            )

            for item in initial_records:
                author = item['author']
                cursor.execute(
                    """
                    SELECT author_id
                    FROM authors
                    WHERE first_name = ?
                      AND last_name = ?
                      AND middle_name IS ?;
                    """,
                    (
                        author['first_name'],
                        author['last_name'],
                        author['middle_name']
                    )
                )
                author_id = cursor.fetchone()[0]

                cursor.execute(
                    """
                    INSERT INTO books (title, author_id)
                    VALUES (?, ?);
                    """,
                    (item['title'], author_id)
                )
