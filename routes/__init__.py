from routes.api import api, books_ns, authors_ns
from routes.authors import Authors, AuthorDetails
from routes.books import Books, BookDetails


books_ns.add_resource(Books, '/')
books_ns.add_resource(BookDetails, '/<int:book_id>')
authors_ns.add_resource(Authors, '/')
authors_ns.add_resource(AuthorDetails, '/<int:author_id>')