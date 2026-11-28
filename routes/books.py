import sqlite3
from flask import request
from flask_restx import Resource

from routes.api import books_ns
from routes.api_models import (
    book_model,
    create_book_model,
    update_book_model
)
from models.books import (
    Book,
    get_all_books,
    add_book,
    get_book_by_id,
    update_book_by_id,
    delete_book_by_id
)
from models.authors import (
    Author,
    get_author_by_id,
    get_author_by_name,
    add_author
)


class Books(Resource):
    @books_ns.doc('get_books', description='Get all books')
    @books_ns.marshal_list_with(book_model)
    def get(self):
        books = get_all_books()
        return books, 200

    @books_ns.doc('add_book', description='Add a new book')
    @books_ns.expect(create_book_model, validate=True)
    @books_ns.marshal_with(book_model, code=201)
    @books_ns.response(400, 'Validation error')
    @books_ns.response(404, 'Author not found.')
    @books_ns.response(409, 'Book already exists.')
    def post(self):
        data = request.get_json()

        if not data:
            return {"message": "Request body cannot be empty."}, 400

        if ('author_id' in data) == ('author' in data):
            return {"message": "Provide either author_id or author."}, 400

        elif 'author_id' in data:
            author = get_author_by_id(data['author_id'])

            if author is None:
                return {
                    'message': (
                        f"Author with id {data['author_id']} "
                        "doesn't exist in database."
                    )
                }, 404

        else:
            author_data = Author(**data['author'])
            author = get_author_by_name(author_data)
            if author is None:
                author = add_author(author_data)

        try:
            book = Book(
                title=data['title'],
                author=author
            )
            book = add_book(book, author.author_id)
        except sqlite3.IntegrityError:
            return {'message': 'Book already exists.'}, 409

        return book, 201


class BookDetails(Resource):
    @books_ns.doc(
        'get_book',
        description='Get a book by its ID',
        params={'book_id': 'Book ID'}
    )
    @books_ns.marshal_with(book_model, code=200)
    @books_ns.response(404, 'Book not found.')
    def get(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        return book, 200

    @books_ns.doc(
        'update_book',
        description="Update book's title by its ID",
        params={'book_id': 'Book ID'}
    )
    @books_ns.expect(update_book_model, validate=True)
    @books_ns.response(204, 'Book successfully updated.')
    @books_ns.response(404, 'Book not found.')
    @books_ns.response(409, 'Book already exists.')
    def patch(self, book_id: int):
        book = get_book_by_id(book_id)

        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        data = request.get_json()
        updated_book = Book(
            book_id=book_id,
            title=data['title'],
            author=book.author
        )

        try:
            update_book_by_id(updated_book, book.author.author_id)
        except sqlite3.IntegrityError:
            return {'message': 'Book already exists.'}, 409

        return '', 204

    @books_ns.doc(
        'delete_book',
        description='Delete a book by its ID',
        params={'book_id': 'Book ID'}
    )
    @books_ns.response(404, 'Book not found.')
    @books_ns.response(204, 'Book successfully deleted.')
    def delete(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        delete_book_by_id(book_id)

        return '', 204