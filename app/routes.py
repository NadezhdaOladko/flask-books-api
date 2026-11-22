from flask import Flask, request
from flask_restx import Api, Resource, fields

from models import BOOKS, DATABASE_NAME, init_db
from models_books import (
    Book,
    get_all_books,
    add_book,
    get_book_by_id,
    delete_book_by_id,
    update_book_by_id
)
from models_authors import (
    Author,
    get_author_by_id,
    add_author,
    get_books_by_author_id,
    delete_author_by_id
)


app = Flask(__name__)
api = Api(
    app,
    title='Books API',
    version='1.0',
    description='REST API for managing books'
)

author_model = api.model('Author', {
    'author_id': fields.Integer(readonly=True),
    'first_name': fields.String,
    'last_name': fields.String,
    'middle_name': fields.String
})

author_input_model = api.model('AuthorInput', {
    'first_name': fields.String(required=True),
    'last_name': fields.String(required=True),
    'middle_name': fields.String
})

book_model = api.model('Book', {
    'book_id': fields.Integer(readonly=True),
    'title': fields.String,
    'author': fields.Nested(author_model)
})

create_book_model = api.model('CreateBook', {
    'title': fields.String(required=True),
    'author_id': fields.Integer,
    'author': fields.Nested(author_input_model)
})

update_book_model = api.model('UpdateBook', {
    'title': fields.String(required=True),
    'author_id': fields.Integer(required=True)
})


class Books(Resource):
    @api.doc('get_books', description='Get all books')
    @api.marshal_list_with(book_model)
    def get(self):
        books = get_all_books()
        return books, 200

    @api.doc('add_book', description='Add a new book')
    @api.expect(create_book_model, validate=True)
    @api.marshal_with(book_model, code=201)
    @api.response(400, 'Validation error')
    @api.response(404, 'Author not found.')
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
            author = Author(**data['author'])
            author = add_author(author)

        book = Book(
            title=data['title'],
            author=author
        )
        book = add_book(book, author.author_id)

        return book, 201


class BookDetails(Resource):
    @api.doc(
        'get_book',
        description='Get a book by its ID',
        params={'book_id': 'Book ID'}
    )
    @api.marshal_with(book_model, code=200)
    @api.response(404, 'Book not found.')
    def get(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        return book, 200

    @api.doc(
        'update_book',
        description='Update a book by its ID',
        params={'book_id': 'Book ID'}
    )
    @api.expect(update_book_model, validate=True)
    @api.response(204, 'Book successfully updated.')
    @api.response(404, 'Book or author not found.')
    def put(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        data = request.get_json()
        author = get_author_by_id(data['author_id'])
        if author is None:
            return {
                'message': (
                    f"Author with id {data['author_id']} "
                    "doesn't exist in database."
                )
            }, 404

        updated_book = Book(
            book_id=book_id,
            title=data['title'],
            author=author
        )
        update_book_by_id(updated_book, author.author_id)

        return '', 204

    @api.doc(
        'delete_book',
        description='Delete a book by its ID',
        params={'book_id': 'Book ID'}
    )
    @api.response(404, 'Book not found.')
    @api.response(204, 'Book successfully deleted.')
    def delete(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        delete_book_by_id(book_id)

        return '', 204


class Authors(Resource):
    @api.doc('add_author', description='Add a new author.')
    @api.expect(author_input_model, validate=True)
    @api.marshal_with(author_model, code=201)
    @api.response(400, 'Validation error.')
    def post(self):
        data = request.get_json()
        if not data:
            return {'message': 'Request body cannot be empty.'}, 400

        author = Author(**data)
        author = add_author(author)

        return author, 201


class AuthorDetails(Resource):
    @api.doc(
        'get_author',
        description='Get books by author ID',
        params={'author_id': 'Author ID'}
    )
    @api.marshal_list_with(book_model, code=200)
    @api.response(404, 'Author not found.')
    def get(self, author_id: int):
        author = get_author_by_id(author_id)
        if author is None:
            return {'message': f"Author with id {author_id} doesn't exist in database."}, 404

        books = get_books_by_author_id(author_id)

        return books, 200

    @api.doc(
        'delete_author',
        description='Delete an author by its ID',
        params={'author_id': 'Author ID'}
    )
    @api.response(404, 'Author not found.')
    @api.response(204, 'Author successfully deleted.')
    def delete(self, author_id: int):
        author = get_author_by_id(author_id)
        if author is None:
            return {'message': f"Author with id {author_id} doesn't exist in database."}, 404

        delete_author_by_id(author_id)

        return '', 204


api.add_resource(Books, '/api/books/')
api.add_resource(BookDetails, '/api/books/<int:book_id>')
api.add_resource(Authors, '/api/authors/')
api.add_resource(AuthorDetails, '/api/authors/<int:author_id>')


if __name__ == '__main__':
    import sqlite3

    with sqlite3.connect(DATABASE_NAME) as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT EXISTS(SELECT 1 FROM books)")
        books_exist = cursor.fetchone()[0]

        cursor.execute("SELECT EXISTS(SELECT 1 FROM authors)")
        authors_exist = cursor.fetchone()[0]

        if not books_exist and not authors_exist:
            init_db(initial_records=BOOKS)

    app.run(debug=False)
