import pytest
from app import create_app, db


@pytest.fixture
def app(tmp_path):
    banco_teste = tmp_path / "sacp_teste.db"

    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "chave-exclusiva-dos-testes",
        "SQLALCHEMY_DATABASE_URI": (
            f"sqlite:///{banco_teste.as_posix()}"
        ),
        "WTF_CSRF_ENABLED": True,
        "RATELIMIT_ENABLED": False,
    })

    assert app.config["SQLALCHEMY_DATABASE_URI"].startswith(
        "sqlite:///"
    )

    with app.app_context():
        db.create_all()

    yield app


@pytest.fixture
def client(app):
    return app.test_client()
