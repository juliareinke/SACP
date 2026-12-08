from app import db
from app.models import Usuario
from app.models import Usuario, Pessoa, Acompanhamento, Tarefa
from datetime import date

def test_recepcao_nao_acessa_modulos_restritos(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Recepção Teste",
            email="recepcao@example.com",
            perfil="recepcao",
            ativo=True
        )

        usuario.definir_senha("SenhaTeste123!")

        db.session.add(usuario)
        db.session.commit()

    from test_auth import obter_token_csrf

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "recepcao@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302

    rotas_restritas = [
        "/acompanhamentos/",
        "/tarefas/",
        "/pequenos-grupos/",
        "/discipulados/",
        "/ebd/",
        "/pedidos-oracao/",
        "/relatorios/",
        "/usuarios/"
    ]

    for rota in rotas_restritas:
        resposta = client.get(rota)

        assert resposta.status_code == 403, (
            f"A rota {rota} retornou "
            f"{resposta.status_code}, esperado 403."
        )


def test_lider_tem_acesso_limitado(client, app):
    with app.app_context():
        usuario = Usuario(
            nome="Líder Teste",
            email="lider@example.com",
            perfil="lider",
            ativo=True
        )

        usuario.definir_senha("SenhaTeste123!")

        db.session.add(usuario)
        db.session.commit()

    from test_auth import obter_token_csrf

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "lider@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302

    rotas_permitidas = [
        "/pessoas/",
        "/acompanhamentos/",
        "/tarefas/",
        "/pequenos-grupos/",
        "/discipulados/",
        "/ebd/"
    ]

    rotas_restritas = [
        "/pedidos-oracao/",
        "/relatorios/",
        "/usuarios/"
    ]

    for rota in rotas_permitidas:
        resposta = client.get(rota)

        assert resposta.status_code == 200, (
            f"A rota {rota} retornou "
            f"{resposta.status_code}, esperado 200."
        )

    for rota in rotas_restritas:
        resposta = client.get(rota)

        assert resposta.status_code == 403, (
            f"A rota {rota} retornou "
            f"{resposta.status_code}, esperado 403."
        )
        

def test_lider_nao_acessa_acompanhamento_de_outro_responsavel(client, app):
    with app.app_context():
        lider = Usuario(
            nome="Líder Teste",
            email="lider@example.com",
            perfil="lider",
            ativo=True
        )
        lider.definir_senha("SenhaTeste123!")

        outro_lider = Usuario(
            nome="Outro Líder",
            email="outro@example.com",
            perfil="lider",
            ativo=True
        )
        outro_lider.definir_senha("SenhaTeste123!")

        pessoa = Pessoa(
            nome="Pessoa Teste",
            situacao_igreja="membro",
            ativo=True
        )

        db.session.add_all([lider, outro_lider, pessoa])
        db.session.flush()

        acompanhamento_proprio = Acompanhamento(
            pessoa_id=pessoa.id,
            responsavel_id=lider.id,
            tipo="outro",
            prioridade="normal",
            data_inicio=date.today(),
            status="ativo"
        )

        acompanhamento_alheio = Acompanhamento(
            pessoa_id=pessoa.id,
            responsavel_id=outro_lider.id,
            tipo="outro",
            prioridade="normal",
            data_inicio=date.today(),
            status="ativo"
        )

        db.session.add_all([
            acompanhamento_proprio,
            acompanhamento_alheio
        ])
        db.session.commit()

        id_proprio = acompanhamento_proprio.id
        id_alheio = acompanhamento_alheio.id

    from test_auth import obter_token_csrf

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "lider@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302

    resposta = client.get(
        f"/acompanhamentos/{id_proprio}"
    )
    assert resposta.status_code == 200

    resposta = client.get(
        f"/acompanhamentos/{id_alheio}"
    )
    assert resposta.status_code == 403


def test_lider_nao_acessa_tarefa_de_outro_responsavel(client, app):
    with app.app_context():
        lider = Usuario(
            nome="Líder Teste",
            email="lider@example.com",
            perfil="lider",
            ativo=True
        )
        lider.definir_senha("SenhaTeste123!")

        outro_lider = Usuario(
            nome="Outro Líder",
            email="outro@example.com",
            perfil="lider",
            ativo=True
        )
        outro_lider.definir_senha("SenhaTeste123!")

        pessoa = Pessoa(
            nome="Pessoa Teste",
            situacao_igreja="membro",
            ativo=True
        )

        db.session.add_all([lider, outro_lider, pessoa])
        db.session.flush()

        tarefa_propria = Tarefa(
            titulo="Tarefa do Líder",
            pessoa_id=pessoa.id,
            responsavel_id=lider.id,
            prioridade="normal",
            prazo=date.today(),
            status="pendente"
        )

        tarefa_alheia = Tarefa(
            titulo="Tarefa de Outro Líder",
            pessoa_id=pessoa.id,
            responsavel_id=outro_lider.id,
            prioridade="normal",
            prazo=date.today(),
            status="pendente"
        )

        db.session.add_all([tarefa_propria, tarefa_alheia])
        db.session.commit()

        id_proprio = tarefa_propria.id
        id_alheio = tarefa_alheia.id

    from test_auth import obter_token_csrf

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "lider@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302

    resposta = client.get(f"/tarefas/{id_proprio}")
    assert resposta.status_code == 200

    resposta = client.get(f"/tarefas/{id_alheio}")
    assert resposta.status_code == 403


def test_lider_visualiza_apenas_seus_registros_nas_listagens(client, app):
    with app.app_context():
        lider = Usuario(
            nome="Líder Teste",
            email="lider@example.com",
            perfil="lider",
            ativo=True
        )
        lider.definir_senha("SenhaTeste123!")

        outro_lider = Usuario(
            nome="Outro Líder",
            email="outro@example.com",
            perfil="lider",
            ativo=True
        )
        outro_lider.definir_senha("SenhaTeste123!")

        pessoa = Pessoa(
            nome="Pessoa Teste",
            situacao_igreja="membro",
            ativo=True
        )

        db.session.add_all([lider, outro_lider, pessoa])
        db.session.flush()

        acompanhamentos = [
            Acompanhamento(
                pessoa_id=pessoa.id,
                responsavel_id=lider.id,
                tipo="visita",
                prioridade="normal",
                data_inicio=date.today(),
                status="ativo"
            ),
            Acompanhamento(
                pessoa_id=pessoa.id,
                responsavel_id=outro_lider.id,
                tipo="outro",
                prioridade="normal",
                data_inicio=date.today(),
                status="ativo"
            )
        ]

        tarefas = [
            Tarefa(
                titulo="Tarefa visível do Líder",
                pessoa_id=pessoa.id,
                responsavel_id=lider.id,
                prioridade="normal",
                prazo=date.today(),
                status="pendente"
            ),
            Tarefa(
                titulo="Tarefa restrita de Outro Líder",
                pessoa_id=pessoa.id,
                responsavel_id=outro_lider.id,
                prioridade="normal",
                prazo=date.today(),
                status="pendente"
            )
        ]

        db.session.add_all(acompanhamentos + tarefas)
        db.session.commit()

        id_acompanhamento_proprio = acompanhamentos[0].id
        id_acompanhamento_alheio = acompanhamentos[1].id

    from test_auth import obter_token_csrf

    token = obter_token_csrf(client)

    resposta = client.post(
        "/auth/login",
        data={
            "email": "lider@example.com",
            "senha": "SenhaTeste123!",
            "csrf_token": token
        }
    )

    assert resposta.status_code == 302

    resposta = client.get("/acompanhamentos/")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert (
        f"/acompanhamentos/{id_acompanhamento_proprio}"
        in html
    )
    assert (
        f"/acompanhamentos/{id_acompanhamento_alheio}"
        not in html
    )

    resposta = client.get("/tarefas/")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Tarefa visível do Líder" in html
    assert "Tarefa restrita de Outro Líder" not in html
