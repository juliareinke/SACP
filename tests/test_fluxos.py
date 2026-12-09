from datetime import date
from app import db
from app.models import (
    Pessoa,
    Acompanhamento,
    RegistroAcompanhamento,
    Tarefa,
)
from test_pessoas import obter_csrf


def preparar_cenario(app, criar_usuario):
    admin_id = criar_usuario(
        nome="Administrador Teste",
        email="admin@example.com",
        perfil="admin",
    )

    with app.app_context():
        pessoa = Pessoa(
            nome="Maria Teste",
            situacao_igreja="membro",
            ativo=True,
        )

        db.session.add(pessoa)
        db.session.commit()

        pessoa_id = pessoa.id

    return admin_id, pessoa_id


def test_criar_acompanhamento(
    client, app, criar_usuario, fazer_login
):
    admin_id, pessoa_id = preparar_cenario(
        app, criar_usuario
    )

    resposta = fazer_login(email="admin@example.com")
    assert resposta.status_code == 302

    token = obter_csrf(client, "/acompanhamentos/novo")

    resposta = client.post(
        "/acompanhamentos/novo",
        data={
            "csrf_token": token,
            "pessoa_id": pessoa_id,
            "responsavel_id": admin_id,
            "tipo": "pastoral",
            "prioridade": "alta",
            "data_inicio": date.today().isoformat(),
            "observacao": "Acompanhamento de teste",
        },
    )

    assert resposta.status_code == 302

    with app.app_context():
        acompanhamento = db.session.scalar(
            db.select(Acompanhamento).where(
                Acompanhamento.pessoa_id == pessoa_id
            )
        )

        assert acompanhamento is not None
        assert acompanhamento.tipo == "pastoral"
        assert acompanhamento.prioridade == "alta"
        assert acompanhamento.status == "ativo"
        assert acompanhamento.responsavel_id == admin_id


def test_adicionar_registro_acompanhamento(
    client, app, criar_usuario, fazer_login
):
    admin_id, pessoa_id = preparar_cenario(
        app, criar_usuario
    )

    with app.app_context():
        acompanhamento = Acompanhamento(
            pessoa_id=pessoa_id,
            responsavel_id=admin_id,
            tipo="pastoral",
            prioridade="normal",
            data_inicio=date.today(),
            status="ativo",
        )

        db.session.add(acompanhamento)
        db.session.commit()

        acompanhamento_id = acompanhamento.id

    resposta = fazer_login(email="admin@example.com")
    assert resposta.status_code == 302

    rota = (
        f"/acompanhamentos/"
        f"{acompanhamento_id}/registros/novo"
    )

    token = obter_csrf(client, rota)

    resposta = client.post(
        rota,
        data={
            "csrf_token": token,
            "tipo": "visita",
            "observacao": "Visita realizada com sucesso",
        },
    )

    assert resposta.status_code == 302

    with app.app_context():
        registro = db.session.scalar(
            db.select(RegistroAcompanhamento).where(
                RegistroAcompanhamento.acompanhamento_id
                == acompanhamento_id
            )
        )

        assert registro is not None
        assert registro.tipo == "visita"
        assert registro.usuario_id == admin_id
        assert registro.observacao == (
            "Visita realizada com sucesso"
        )


def test_criar_tarefa(
    client, app, criar_usuario, fazer_login
):
    admin_id, pessoa_id = preparar_cenario(
        app, criar_usuario
    )

    resposta = fazer_login(email="admin@example.com")
    assert resposta.status_code == 302

    token = obter_csrf(client, "/tarefas/nova")

    resposta = client.post(
        "/tarefas/nova",
        data={
            "csrf_token": token,
            "titulo": "Realizar visita pastoral",
            "descricao": "Visitar a pessoa cadastrada",
            "pessoa_id": pessoa_id,
            "acompanhamento_id": 0,
            "responsavel_id": admin_id,
            "prioridade": "alta",
            "prazo": date.today().isoformat(),
        },
    )

    assert resposta.status_code == 302

    with app.app_context():
        tarefa = db.session.scalar(
            db.select(Tarefa).where(
                Tarefa.titulo == "Realizar visita pastoral"
            )
        )

        assert tarefa is not None
        assert tarefa.pessoa_id == pessoa_id
        assert tarefa.responsavel_id == admin_id
        assert tarefa.status == "pendente"
        assert tarefa.prioridade == "alta"
        assert tarefa.acompanhamento_id is None


def test_concluir_tarefa(
    client, app, criar_usuario, fazer_login
):
    admin_id, pessoa_id = preparar_cenario(
        app, criar_usuario
    )

    with app.app_context():
        tarefa = Tarefa(
            titulo="Tarefa para conclusão",
            pessoa_id=pessoa_id,
            responsavel_id=admin_id,
            prioridade="normal",
            prazo=date.today(),
            status="pendente",
        )

        db.session.add(tarefa)
        db.session.commit()

        tarefa_id = tarefa.id

    resposta = fazer_login(email="admin@example.com")
    assert resposta.status_code == 302

    token = obter_csrf(client, f"/tarefas/{tarefa_id}")

    resposta = client.post(
        f"/tarefas/{tarefa_id}/concluir",
        data={"csrf_token": token},
    )

    assert resposta.status_code == 302

    with app.app_context():
        tarefa = db.session.get(Tarefa, tarefa_id)

        assert tarefa.status == "concluida"
        assert tarefa.data_conclusao is not None
