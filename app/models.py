import sqlite3

DATA = [
    {'id': 0, 'title': 'A Byte of Python', 'author': 'Swaroop C. H.'},
    {'id': 1, 'title': 'Moby-Dick; or, The Whale', 'author': 'Herman Melville'},
    {'id': 3, 'title': 'War and Peace', 'author': 'Leo Tolstoy'},
]

AUTHORS = [
    {
        'first_name': 'C. H.',
        'last_name': 'Swaroop',
        'middle_name': None
    },
    {
        'first_name': 'Herman',
        'last_name': 'Melville',
        'middle_name': None
    },
    {
        'first_name': 'Leo',
        'last_name': 'Tolstoy',
        'middle_name': None
    },
]

DATABASE_NAME = 'table_books.db'


def _table_exists(cursor: sqlite3.Cursor, tablename: str) -> bool:
    cursor.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table' AND name = ?;
        """,
        (tablename,)
    )
    return cursor.fetchone() is not None


def init_db(initial_records: list[dict]) -> None:
    with sqlite3.connect(DATABASE_NAME) as conn:
        conn.execute('PRAGMA foreign_keys = ON')
        cursor = conn.cursor()

        if not _table_exists(cursor, 'authors'):
            cursor.execute(
                """
                CREATE TABLE authors (
                    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    middle_name TEXT
                );
                """
            )

            cursor.executemany(
                """
                INSERT INTO authors (first_name, last_name, middle_name)
                VALUES (:first_name, :last_name, :middle_name);
                """,
                AUTHORS
            )

        if not _table_exists(cursor, 'books'):
            cursor.execute(
                """
                CREATE TABLE books (
                    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author_id INTEGER NOT NULL
                        REFERENCES authors(author_id)
                        ON DELETE CASCADE
                );
                """
            )

            for item in initial_records:
                author = next(
                    author for author in AUTHORS
                    if (
                        f"{author['first_name']} {author['last_name']}"
                        == item['author']
                        or (
                            author['first_name'] == 'C. H.'
                            and author['last_name'] == 'Swaroop'
                            and item['author'] == 'Swaroop C. H.'
                        )
                    )
                )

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
