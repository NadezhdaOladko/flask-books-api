from flask import Flask, request
from flask_restx import Api, Resource
from marshmallow import ValidationError

from models import DATA, init_db
from models_books import (
    get_all_books,
    add_book,
    get_book_by_id,
    delete_book_by_id,
    update_book_by_id,
    Book
)
from models_authors import (
    get_author_by_id,
    add_author,
    get_books_by_author_id,
    delete_author_by_id
)
from schemas import BookSchema, AuthorSchema

app = Flask(__name__)
api = Api(
    app,
    title='Books API',
    version='1.0',
    description='REST API for managing books'
)


class Books(Resource):
    def get(self):
        schema = BookSchema()
        return schema.dump(get_all_books(), many=True), 200

    def post(self):
        data = request.get_json()
        schema = BookSchema()
        try:
            data = schema.load(data)
        except ValidationError as exc:
            return exc.messages, 400

        if 'author_id' in data:
            author_id = data['author_id']
            author = get_author_by_id(author_id)
            if author is None:
                return {'message': f"Author with id {author_id} doesn't exist in database."}, 400
        else:
            author = add_author(data['author'])
            author_id = author['author_id']

        book = Book(
            title=data['title'],
            author=author
        )
        book = add_book(book, author_id)
        return BookSchema().dump(book), 201


class BookDetails(Resource):
    def get(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404
        return BookSchema().dump(book), 200

    def put(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        data = request.get_json()
        schema = BookSchema()
        try:
            data = schema.load(data)
        except ValidationError as exc:
            return exc.messages, 400

        if 'author_id' not in data:
            return {'message': 'Field author_id is required for PUT.'}, 400

        author_id = data['author_id']
        author = get_author_by_id(author_id)

        if author is None:
            return {'message': f"Author with id {author_id} doesn't exist in database."}, 404

        updated_book = Book(
            id=book_id,
            title=data['title'],
            author=author
        )
        update_book_by_id(updated_book, author_id)
        return '', 204

    def delete(self, book_id: int):
        book = get_book_by_id(book_id)
        if book is None:
            return {'message': f"Book with id {book_id} doesn't exist in database."}, 404

        delete_book_by_id(book_id)
        return '', 204


class Authors(Resource):
    def post(self):
        data = request.get_json()
        schema = AuthorSchema()
        try:
            data = schema.load(data)
        except ValidationError as exc:
            return exc.messages, 400

        author = {
            'first_name': data['first_name'],
            'last_name': data['last_name'],
            'middle_name': data.get('middle_name')
        }
        author = add_author(author)
        return AuthorSchema().dump(author), 201


class AuthorDetails(Resource):
    def get(self, author_id: int):
        author = get_author_by_id(author_id)
        if author is None:
            return {'message': f"Author with id {author_id} doesn't exist in database."}, 404

        books = get_books_by_author_id(author_id)
        return BookSchema(many=True).dump(books), 200

    def delete(self, author_id: int):
        author = get_author_by_id(author_id)
        if author is None:
            return {'message': f"Author with id {author_id} doesn't exist in database."}, 404

        delete_author_by_id(author_id)
        return '', 204


api.add_resource(Books, '/api/books')
api.add_resource(BookDetails, '/api/books/<int:book_id>')
api.add_resource(Authors, '/api/authors/')
api.add_resource(AuthorDetails, '/api/authors/<int:author_id>')

if __name__ == '__main__':
    init_db(initial_records=DATA)
    app.run(debug=True)
