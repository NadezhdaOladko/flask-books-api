from flask_restx import Api


api = Api(
    title='Books API',
    version='1.0',
    description='API for managing books and authors'
)

books_ns = api.namespace('books', description='Books operations')
authors_ns = api.namespace('authors', description='Authors operations')
