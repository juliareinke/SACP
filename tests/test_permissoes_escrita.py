from app import db
from app.models import Pessoa
from test_pessoas import obter_csrf


def test_lider_pode_criar_pessoa(
    client, app, criar_usuario, fazer_login
):
    criar_usuario(perfil="lider")
    resposta = fazer_login()
    assert resposta.status_code == 302

    token = obter_csrf(client, "/pessoas/nova")

    resposta = client.post(
        "/pessoas/nova",
        data={
            "csrf_token": token,
            "nome": "Pessoa Cadastrada pelo Líder",
            "situacao_igreja": "membro"
        }
    )

    assert resposta.status_code == 302

    with app.app_context():
        pessoa = db.session.scalar(
            db.select(Pessoa).where(
                Pessoa.nome == "Pessoa Cadastrada pelo Líder"
            )
        )

        assert pessoa is not None



def test_lider_nao_pode_inativar_pessoa(
    client, app, criar_usuario, fazer_login
):
    criar_usuario(perfil="lider")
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
    data={"csrf_token": token}
    
    resposta = client.post(
        f"/pessoas/{pessoa_id}/inativar",
        data={"csrf_token": token}
    )

    assert resposta.status_code == 403
    
    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)
        assert pessoa.ativo is True


def test_lider_nao_pode_reativar_pessoa(
    client, app, criar_usuario, fazer_login
):
    criar_usuario(perfil="lider")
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
    data={"csrf_token": token}

    resposta = client.post(
        f"/pessoas/{pessoa_id}/reativar",
        data={"csrf_token": token}
    )

    assert resposta.status_code == 403

    with app.app_context():
        pessoa = db.session.get(Pessoa, pessoa_id)
        assert pessoa.ativo is False
