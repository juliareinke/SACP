import pytest
from app import create_app, db
from app.models import Usuario, Pessoa
import re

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


@pytest.fixture
def criar_usuario(app):
    def _criar_usuario(
        nome="Usuário Teste",
        email="teste@example.com",
        senha="SenhaTeste123!",
        perfil="recepcao",
        ativo=True
    ):
        with app.app_context():
            usuario = Usuario(
                nome=nome,
                email=email,
                perfil=perfil,
                ativo=ativo
            )

            usuario.definir_senha(senha)

            db.session.add(usuario)
            db.session.commit()

            return usuario.id

    return _criar_usuario


@pytest.fixture
def fazer_login(client):
    def _fazer_login(
        email="teste@example.com",
        senha="SenhaTeste123!"
    ):
        resposta_login = client.get("/auth/login")

        resultado = re.search(
            rb'name="csrf_token"[^>]*value="([^"]+)"',
            resposta_login.data
        )

        assert resultado is not None

        token = resultado.group(1).decode()

        resposta = client.post(
            "/auth/login",
            data={
                "email": email,
                "senha": senha,
                "csrf_token": token
            }
        )

        return resposta

    return _fazer_login


@pytest.fixture
def cenario_lideres(app, criar_usuario):
    lider_id = criar_usuario(
        nome="Líder Teste",
        email="lider@example.com",
        perfil="lider"
    )

    outro_lider_id = criar_usuario(
        nome="Outro Líder",
        email="outro@example.com",
        perfil="lider"
    )

    with app.app_context():
        pessoa = Pessoa(
            nome="Pessoa Teste",
            situacao_igreja="membro",
            ativo=True
        )

        db.session.add(pessoa)
        db.session.commit()

        pessoa_id = pessoa.id

    return {
        "lider_id": lider_id,
        "outro_lider_id": outro_lider_id,
        "pessoa_id": pessoa_id
    }
