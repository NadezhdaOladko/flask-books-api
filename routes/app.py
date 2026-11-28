from flask import Flask

from models.init_db import BOOKS, DATABASE_NAME, init_db
from routes import api


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config['DATABASE'] = DATABASE_NAME

    if test_config:
        app.config.update(test_config)

    api.init_app(app)

    init_db(
        initial_records=BOOKS,
        database_name=app.config['DATABASE']
    )

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=False)