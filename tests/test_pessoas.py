import re
from app import db
from app.models import Pessoa


def obter_csrf(client, rota):
    resposta = client.get(rota)

    assert resposta.status_code == 200

    resultado = re.search(
        rb'name="csrf_token"[^>]*value="([^"]+)"',
        resposta.data
    )

    assert resultado is not None, "Token CSRF não encontrado"

    return resultado.group(1).decode()


def test_criar_pessoa(client, app, criar_usuario, fazer_login):
    criar_usuario(perfil="admin")
    fazer_login()

    token = obter_csrf(client, "/pessoas/nova")

    resposta = client.post(
        "/pessoas/nova",
        data={
            "csrf_token": token,
            "nome": "Maria Silva",
            "telefone": "62999999999",
            "email": "maria@example.com",
            "estado_civil": "casado",
            "tem_filhos": "sim",
            "situacao_igreja": "membro",
        }
    )

    assert resposta.status_code == 302

    with app.app_context():
        pessoa = db.session.scalar(
            db.select(Pessoa).where(
                Pessoa.nome == "Maria Silva"
            )
        )

        assert pessoa is not None
        assert pessoa.telefone == "62999999999"
        assert pessoa.email == "maria@example.com"
        assert pessoa.tem_filhos is True
        assert pessoa.situacao_igreja == "membro"


def test_editar_pessoa(client, app, criar_usuario, fazer_login):
    criar_usuario(perfil="admin")
    fazer_login()

    with app.app_context():
        pessoa = Pessoa(
            nome="Nome Original",
            situacao_igreja="visitante",
            ativo=True
        )
        db.session.add(pessoa)
        db.session.commit()
        pessoa_id = pessoa.id

    rota = f"/pessoas/{pessoa_id}/editar"
    token = obter_csrf(client, rota)

    resposta = client.post(
        rota,
        data={
            "csrf_token": token,
            "nome": "Nome Atualizado",
            "telefone": "62988888888",
            "estado_civil": "solteiro",
            "tem_filhos": "nao",
            "situacao_igreja": "congregado",
        }
    )

    assert resposta.status_code == 302

    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)

        assert pessoa.nome == "Nome Atualizado"
        assert pessoa.telefone == "62988888888"
        assert pessoa.tem_filhos is False
        assert pessoa.situacao_igreja == "congregado"


def test_inativar_pessoa(client, app, criar_usuario, fazer_login):
    criar_usuario(perfil="admin")
    fazer_login()

    with app.app_context():
        pessoa = Pessoa(
            nome="Pessoa Ativa",
            situacao_igreja="membro",
            ativo=True
        )
        db.session.add(pessoa)
        db.session.commit()
        pessoa_id = pessoa.id

    token = obter_csrf(client, f"/pessoas/{pessoa_id}")

    resposta = client.post(
        f"/pessoas/{pessoa_id}/inativar",
        data={"csrf_token": token}
    )

    assert resposta.status_code == 302

    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)
        assert pessoa.ativo is False


def test_reativar_pessoa(client, app, criar_usuario, fazer_login):
    criar_usuario(perfil="admin")
    fazer_login()

    with app.app_context():
        pessoa = Pessoa(
            nome="Pessoa Inativa",
            situacao_igreja="membro",
            ativo=False
        )
        db.session.add(pessoa)
        db.session.commit()
        pessoa_id = pessoa.id

    token = obter_csrf(client, f"/pessoas/{pessoa_id}")

    resposta = client.post(
        f"/pessoas/{pessoa_id}/reativar",
        data={"csrf_token": token}
    )

    assert resposta.status_code == 302

    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)
        assert pessoa.ativo is True
