import pytest
from app import create_app
from config import TestingConfig
from extensions import db as _db


@pytest.fixture(scope="function")
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    return app.test_client()
