import re
from app import db
from app.models import Usuario


def obter_token_csrf(client):
    resposta = client.get("/auth/login")

    resultado = re.search(
        rb'name="csrf_token"[^>]*value="([^"]+)"',
        resposta.data
    )

    assert resultado is not None

    return resultado.group(1).decode()


def test_pagina_login_abre(client):
    resposta = client.get("/auth/login")

    assert resposta.status_code == 200
    assert "Bem-vindo".encode() in resposta.data


def test_pessoas_exige_login(client):
    resposta = client.get("/pessoas/")

    assert resposta.status_code == 302
    assert "/auth/login" in resposta.headers["Location"]


def test_login_com_credenciais_validas(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Usuário Teste",
            email="teste@example.com",
            perfil="recepcao",
            ativo=True
        )

        usuario.definir_senha("SenhaTeste123!")

        db.session.add(usuario)
        db.session.commit()

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "teste@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/")


def test_login_com_senha_incorreta(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Usuário Teste",
            email="teste@example.com",
            perfil="recepcao",
            ativo=True
        )

        usuario.definir_senha("SenhaCorreta123!")

        db.session.add(usuario)
        db.session.commit()

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "teste@example.com",
            "senha": "SenhaErrada123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 200
    assert "E-mail ou senha inválidos." in resposta.get_data(as_text=True)

    resposta = client.get("/pessoas/")
    assert resposta.status_code == 302
    

def test_usuario_desativado_nao_faz_login(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Usuário Desativado",
            email="desativado@example.com",
            perfil="recepcao",
            ativo=False
        )

        usuario.definir_senha("SenhaTeste123!")

        db.session.add(usuario)
        db.session.commit()

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "desativado@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 200
    assert "E-mail ou senha inválidos." in resposta.get_data(as_text=True)

    resposta = client.get("/pessoas/")
    assert resposta.status_code == 302
        

def test_sessao_revogada_apos_desativacao(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Usuário Teste",
            email="sessao@example.com",
            perfil="recepcao",
            ativo=True
        )

        usuario.definir_senha("SenhaTeste123!")

        db.session.add(usuario)
        db.session.commit()

        usuario_id = usuario.id

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "sessao@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302
    assert client.get("/pessoas/").status_code == 200

    with app.app_context():
        usuario = db.session.get(Usuario, usuario_id)
        usuario.ativo = False
        usuario.versao_sessao += 1
        db.session.commit()

    resposta = client.get("/pessoas/")

    assert resposta.status_code == 302
    assert "/auth/login" in resposta.headers["Location"]

    with app.app_context():
        usuario = db.session.get(Usuario, usuario_id)
        usuario.ativo = True
        db.session.commit()

    resposta = client.get("/pessoas/")

    assert resposta.status_code == 302
    assert "/auth/login" in resposta.headers["Location"]

    
def test_sessao_revogada_apos_alteracao_senha(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Usuário Teste",
            email="senha@example.com",
            perfil="recepcao",
            ativo=True
        )

        usuario.definir_senha("SenhaAntiga123!")

        db.session.add(usuario)
        db.session.commit()

        usuario_id = usuario.id

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "senha@example.com",
            "senha": "SenhaAntiga123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302
    assert client.get("/pessoas/").status_code == 200

    with app.app_context():
        usuario = db.session.get(Usuario, usuario_id)
        usuario.definir_senha("SenhaNova123!")
        usuario.versao_sessao += 1
        db.session.commit()

    resposta = client.get("/pessoas/")

    assert resposta.status_code == 302
    assert "/auth/login" in resposta.headers["Location"]

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "senha@example.com",
            "senha": "SenhaAntiga123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 200

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "senha@example.com",
            "senha": "SenhaNova123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302
    assert client.get("/pessoas/").status_code == 200
    

def test_sessao_revogada_apos_alteracao_senha(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Usuário Teste",
            email="senha@example.com",
            perfil="recepcao",
            ativo=True
        )

        usuario.definir_senha("SenhaAntiga123!")

        db.session.add(usuario)
        db.session.commit()

        usuario_id = usuario.id

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "senha@example.com",
            "senha": "SenhaAntiga123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302
    assert client.get("/pessoas/").status_code == 200

    with app.app_context():
        usuario = db.session.get(Usuario, usuario_id)
        usuario.definir_senha("SenhaNova123!")
        usuario.versao_sessao += 1
        db.session.commit()

    resposta = client.get("/pessoas/")

    assert resposta.status_code == 302
    assert "/auth/login" in resposta.headers["Location"]

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "senha@example.com",
            "senha": "SenhaAntiga123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 200
    assert "E-mail ou senha inválidos." in resposta.get_data(
        as_text=True
    )

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "senha@example.com",
            "senha": "SenhaNova123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302
    assert client.get("/pessoas/").status_code == 200

