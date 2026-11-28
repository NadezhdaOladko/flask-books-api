import sqlite3
from flask import request
from flask_restx import Resource

from routes.api import authors_ns
from routes.api_models import (
    author_model,
    author_input_model,
    book_model
)
from models.authors import (
    Author,
    add_author,
    delete_author_by_id,
    get_author_by_id,
    get_books_by_author_id
)


class Authors(Resource):
    @authors_ns.doc('add_author', description='Add a new author.')
    @authors_ns.expect(author_input_model, validate=True)
    @authors_ns.marshal_with(author_model, code=201)
    @authors_ns.response(400, 'Validation error.')
    @authors_ns.response(409, 'Author already exists.')
    def post(self):
        data = request.get_json()
        if not data:
            return {'message': 'Request body cannot be empty.'}, 400

        try:
            author = Author(**data)
            author = add_author(author)
        except sqlite3.IntegrityError:
            return {'message': 'Author already exists.'}, 409

        return author, 201


class AuthorDetails(Resource):
    @authors_ns.doc(
        'get_books_by_author',
        description='Get books by author ID',
        params={'author_id': 'Author ID'}
    )
    @authors_ns.marshal_list_with(book_model, code=200)
    @authors_ns.response(404, 'Author not found.')
    def get(self, author_id: int):
        author = get_author_by_id(author_id)
        if author is None:
            return {'message': f"Author with id {author_id} doesn't exist in database."}, 404

        books = get_books_by_author_id(author_id)

        return books, 200

    @authors_ns.doc(
        'delete_author',
        description='Delete an author by its ID',
        params={'author_id': 'Author ID'}
    )
    @authors_ns.response(404, 'Author not found.')
    @authors_ns.response(204, 'Author successfully deleted.')
    def delete(self, author_id: int):
        author = get_author_by_id(author_id)
        if author is None:
            return {'message': f"Author with id {author_id} doesn't exist in database."}, 404

        delete_author_by_id(author_id)

        return '', 204