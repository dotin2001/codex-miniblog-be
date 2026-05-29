import os

import pytest

os.environ["DATABASE_URI"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-test-secret-key-test"
os.environ["JWT_REFRESH_COOKIE_SECURE"] = "false"
os.environ["JWT_COOKIE_CSRF_PROTECT"] = "false"

from app import create_app
from app.extensions import db
from app.models import Blog, Comment, RefreshToken, User, UserAuth


@pytest.fixture()
def app():
    app = create_app("testing")

    with app.app_context():
        db.create_all()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def app_ctx(app):
    return app


@pytest.fixture()
def models():
    return {
        "User": User,
        "Blog": Blog,
        "Comment": Comment,
        "UserAuth": UserAuth,
        "RefreshToken": RefreshToken,
    }
