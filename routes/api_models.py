from flask_restx import fields

from routes.api import api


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
    'author_id': fields.Integer(description='ID of an existing author'),
    'author': fields.Nested(
        author_input_model,
        description='Data for creating a new author'
    )
})

update_book_model = api.model('UpdateBook', {
    'title': fields.String(required=True)
})