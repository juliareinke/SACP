from app import db
from app.models import Pessoa


def test_edicao_pessoa_sem_csrf(
    client, app, criar_usuario, fazer_login
):
    criar_usuario(
        email="admin@example.com",
        perfil="admin"
    )

    resposta = fazer_login(email="admin@example.com")
    assert resposta.status_code == 302

    with app.app_context():
        pessoa = Pessoa(
            nome="Pessoa Original",
            situacao_igreja="membro",
            ativo=True
        )

        db.session.add(pessoa)
        db.session.commit()

        pessoa_id = pessoa.id

    resposta = client.post(
        f"/pessoas/{pessoa_id}/editar",
        data={
            "nome": "Nome Alterado",
            "situacao_igreja": "membro"
        }
    )

    assert resposta.status_code == 400

    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)

        assert pessoa.nome == "Pessoa Original"


def test_edicao_pessoa_com_csrf_invalido(
    client, app, criar_usuario, fazer_login
):
    criar_usuario(
        email="admin@example.com",
        perfil="admin"
    )

    resposta = fazer_login(email="admin@example.com")
    assert resposta.status_code == 302

    with app.app_context():
        pessoa = Pessoa(
            nome="Pessoa Original",
            situacao_igreja="membro",
            ativo=True
        )

        db.session.add(pessoa)
        db.session.commit()

        pessoa_id = pessoa.id

    resposta = client.post(
        f"/pessoas/{pessoa_id}/editar",
        data={
            "nome": "Nome Alterado",
            "situacao_igreja": "membro",
            "csrf_token": "token-invalido"
        }
    )

    assert resposta.status_code == 400

    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)
        assert pessoa.nome == "Pessoa Original"


def test_inativacao_pessoa_sem_csrf(
    client, app, criar_usuario, fazer_login
):
    criar_usuario(
        email="admin@example.com",
        perfil="admin"
    )

    resposta = fazer_login(email="admin@example.com")
    assert resposta.status_code == 302

    with app.app_context():
        pessoa = Pessoa(
            nome="Pessoa Ativa",
            situacao_igreja="membro",
            ativo=True
        )

        db.session.add(pessoa)
        db.session.commit()

        pessoa_id = pessoa.id

    resposta = client.post(
        f"/pessoas/{pessoa_id}/inativar"
    )

    assert resposta.status_code == 400

    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)

        assert pessoa.ativo is True
