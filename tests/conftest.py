import pytest

from routes.app import create_app


@pytest.fixture
def app(tmp_path):
    database_path = tmp_path / 'test_books.db'
    app = create_app({
        'TESTING': True,
        'DATABASE': str(database_path)
    })

    yield app


@pytest.fixture
def client(app):
    return app.test_client()