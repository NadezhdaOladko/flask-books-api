from flask import Flask

from models.init_db import BOOKS, init_db
from routes import api


app = Flask(__name__)
api.init_app(app)

init_db(initial_records=BOOKS)


if __name__ == '__main__':
    app.run(debug=False)