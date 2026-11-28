# Books API

A RESTful API for managing a book library and its authors, built with Python and Flask.

## Features

- Retrieve a list of all books.
- Retrieve a book by its ID.
- Add a new book with an existing author or create a new author when adding a book.
- Update a book's title.
- Delete a book.
- Create and delete authors.
- Retrieve books by author.
- Retrieve all books written by a specific author.
- Delete an author along with their books using SQLite's `ON DELETE CASCADE`.
- Interactive API documentation with Swagger UI.
- Automated tests with pytest.

## Technologies

- Python
- Flask
- Flask-RESTX
- SQLite
- pytest

## Project Structure

```text
.
├── models/
│   ├── __init__.py
│   ├── authors.py
│   ├── books.py
│   └── init_db.py
├── routes/
│   ├── __init__.py
│   ├── api.py
│   ├── api_models.py
│   ├── app.py
│   ├── authors.py
│   └── books.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_authors.py
│   ├── test_books.py
│   └── test_database.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/NadezhdaOladko/flask-books-api.git
cd flask-books-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Linux / macOS:**
```bash
source .venv/bin/activate
```

**Windows (Git Bash):**
```bash
source .venv/Scripts/activate
```

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

Start the application from the project root:

```bash
python -m routes.app
```

The SQLite database and initial records are created automatically when the application starts.

## API Documentation

After starting the application, open Swagger UI:

[http://127.0.0.1:5000/](http://127.0.0.1:5000/)

The interactive documentation describes available endpoints, request parameters, response models, and HTTP status codes.

## API Endpoints

### Books

| Method | Endpoint | Description |
|---|---|---|
| GET | `/books/` | Get all books |
| POST | `/books/` | Create a book |
| GET | `/books/{book_id}` | Get a book by ID |
| PATCH | `/books/{book_id}` | Update a book's title |
| DELETE | `/books/{book_id}` | Delete a book |

### Authors

| Method | Endpoint | Description |
|---|---|---|
| POST | `/authors/` | Create an author |
| GET | `/authors/{author_id}` | Get all books by an author |
| DELETE | `/authors/{author_id}` | Delete an author and their books |

## Request Examples

### Create a book with an existing author

```json
{
  "title": "The Hobbit",
  "author_id": 1
}
```

### Create a book with a new author

```json
{
  "title": "The Hobbit",
  "author": {
    "first_name": "John",
    "last_name": "Tolkien",
    "middle_name": null
  }
}
```

When creating a book, provide either `author_id` or `author`.

### Create an author

```json
{
  "first_name": "John",
  "last_name": "Tolkien",
  "middle_name": null
}
```

### Update a book

```json
{
  "title": "The Hobbit: There and Back Again"
}
```

## Database

The project uses SQLite with two related tables:

- `authors` — stores author information.
- `books` — stores book information and references authors through a foreign key.

The relationship between authors and books is one-to-many.

Database constraints ensure data integrity:

- A book title must be unique for a particular author.
- An author is uniquely identified by their first name, last name, and middle name.
- Deleting an author automatically deletes their associated books (`ON DELETE CASCADE`).

## Testing

The project uses pytest for automated testing.

Run all tests from the project root:

```bash
pytest -v
```

The test suite covers API endpoints, request validation, database operations, and database initialization.

A temporary SQLite database is used for tests to keep test data isolated from the application database.
