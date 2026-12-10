# SACP — Sistema de Acompanhamento e Cuidado Pastoral

**A web application for managing pastoral care, follow-ups, tasks, and community engagement.**

O **SACP** é uma aplicação web desenvolvida para apoiar a organização do cuidado pastoral em comunidades cristãs. Seu propósito é centralizar informações administrativas sobre pessoas, contatos, acompanhamentos e atividades, facilitando a continuidade do cuidado e a colaboração entre responsáveis.

O sistema foi pensado para substituir controles dispersos em anotações e mensagens, sem se tornar um repositório de aconselhamentos ou informações íntimas.

> **Status:** versão demonstrativa funcional, desenvolvida como projeto acadêmico de extensão. Os módulos principais estão implementados, com 26 testes automatizados aprovados utilizando pytest, além de testes manuais de segurança. A aplicação está hospedada no Render, com banco de dados PostgreSQL e registros fictícios para demonstração. O sistema passou por uma avaliação complementar de usabilidade em dispositivo móvel, que resultou em melhorias na navegação. **A versão disponibilizada não é indicada para utilização operacional com dados pessoais reais sem avaliações adicionais de segurança, privacidade e infraestrutura.**

## Funcionalidades

- **Pessoas e visitantes:** cadastro, consulta, edição, inativação, reativação e filtros por nome, situação na igreja e status.
- **Acompanhamentos pastorais:** registro de responsável, prioridade, situação e histórico de contatos, visitas e encaminhamentos.
- **Tarefas:** responsáveis, prazos, prioridades, conclusão, reabertura e identificação de pendências atrasadas.
- **Dashboards:** indicadores de acompanhamentos e tarefas, itens que precisam de atenção e visão simplificada para a recepção.
- **Pequenos Grupos:** cadastro de grupos, líderes, participantes e histórico de vínculos.
- **Discipulados:** registro de discipulador, pessoa acompanhada e situação do vínculo.
- **Escola Bíblica Dominical (EBD):** gerenciamento de turmas e participação das pessoas.
- **Pedidos de oração:** registro e acompanhamento dos pedidos, com acesso restrito.
- **Relatórios:** indicadores de visitantes, acompanhamentos, registros e tarefas, com filtros por período e exportação CSV.
- **Usuários:** administração de contas, ativação e desativação e controle de acesso por perfil.

## Perfis de acesso

| Perfil | Permissões principais |
| --- | --- |
| **Administrador (`admin`)** | Administração de usuários, cadastros e módulos do sistema. |
| **Liderança pastoral (`pastoral`)** | Gestão de acompanhamentos, tarefas, grupos, discipulados, EBD, pedidos de oração e relatórios. |
| **Líder (`lider`)** | Consulta dos acompanhamentos e tarefas atribuídos à sua conta, além de acesso de consulta aos módulos de Pequenos Grupos, Discipulado e EBD. |
| **Recepção (`recepcao`)** | Cadastro, edição e consulta de informações básicas de pessoas, com painel inicial simplificado. Não possui acesso aos dados pastorais. |

As permissões são verificadas nas rotas do servidor, além da apresentação condicional da interface. Nos módulos de Acompanhamentos e Tarefas, o acesso do Líder também considera o responsável atribuído a cada registro.

## Tecnologias

- **Backend:** Python e Flask.
- **Banco de dados:** PostgreSQL e Flask-SQLAlchemy.
- **Autenticação e formulários:** Flask-Login, Flask-WTF e Werkzeug.
- **Segurança e limitação de requisições:** Flask-Limiter, proteção CSRF e controle de acesso por perfil.
- **Migrações:** Flask-Migrate / Alembic.
- **Frontend:** HTML, CSS, Jinja2 e JavaScript.
- **Testes automatizados:** pytest e SQLite isolado para execução dos testes.
- **Servidor de aplicação:** Gunicorn.
- **Hospedagem:** Render, com PostgreSQL na nuvem.
- **Versionamento:** Git e GitHub.

## Estrutura do projeto

```text
SACP/
├── app/
│   ├── forms/           # Formulários e validações
│   ├── models/          # Modelos e relacionamentos
│   ├── routes/          # Rotas e regras de acesso
│   ├── static/css/      # Estilos
│   ├── templates/       # Páginas HTML/Jinja2
│   ├── permissions.py   # Decorators de autorização
│   └── __init__.py      # Configuração da aplicação
├── docs/
│   └── testes/          # Documentação dos testes de segurança
├── migrations/          # Histórico de migrações do banco
├── tests/                # Testes automatizados com pytest
├── .env.example         # Exemplo das variáveis de ambiente
├── config.py            # Configurações da aplicação
├── requirements-dev.txt  # Dependências adicionais de desenvolvimento
├── requirements.txt     # Dependências Python
└──run.py               # Inicialização local
```

## Executando localmente

### Pré-requisitos

- Python compatível com as dependências do projeto;
- PostgreSQL instalado e em execução;
- Git para clonar o repositório.

### 1. Clone e configure o ambiente

```powershell
git clone https://github.com/juliareinke/SACP.git
cd SACP
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Os comandos acima são para **PowerShell no Windows**. Em outros sistemas, a criação e ativação do ambiente virtual podem utilizar comandos diferentes.

### 2. Configure o banco de dados

Crie um banco PostgreSQL e um usuário com as permissões necessárias para a aplicação.

O sistema utiliza uma URL de conexão para acessar o banco.

### 3. Configure as variáveis de ambiente

O repositório possui um arquivo `.env.example` com as variáveis necessárias.

Copie esse arquivo para criar o `.env`:

```powershell
Copy-Item .env.example .env
```

Depois, preencha o `.env` com os valores do seu ambiente:

```dotenv
SECRET_KEY=coloque_sua_chave_secreta_aqui
DATABASE_URL=postgresql://USUARIO:SENHA@localhost:5433/NOME_DO_BANCO
```

Para gerar uma chave secreta aleatória, execute:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copie o resultado para a variável `SECRET_KEY`.

A porta `5433` corresponde ao ambiente de desenvolvimento original. Ajuste a URL conforme a instalação local do PostgreSQL.

**Importante:** o arquivo `.env` contém informações privadas e não deve ser enviado ao GitHub. Apenas o `.env.example`, com valores fictícios, deve ser versionado.

### 4. Aplique as migrações

```powershell
python -m flask --app run.py db upgrade
```

Esse comando aplica as migrações existentes para preparar as tabelas do banco.

### 5. Crie o administrador inicial

Em um banco recém-configurado, execute:

```powershell
python -m flask --app run.py shell
```

No console interativo:

```python
from getpass import getpass
from app import db
from app.models import Usuario

admin = Usuario(
    nome="Administrador",
    email="admin@example.com",
    perfil="admin",
    ativo=True
)

admin.definir_senha(getpass("Senha inicial: "))

db.session.add(admin)
db.session.commit()
```

O procedimento deve ser realizado apenas uma vez. Utilize um e-mail próprio e uma senha forte.
Após criar o administrador, utilize o e-mail e a senha cadastrados para acessar o sistema. As demais contas podem ser criadas pela área de gerenciamento de usuários.

### 6. Inicie o servidor

```powershell
python run.py
```

Acesse o endereço informado pelo Flask no terminal, normalmente `http://127.0.0.1:5000`.

## Privacidade e segurança

O SACP pode lidar com **dados pessoais sensíveis**, inclusive informações relacionadas à vida religiosa. Por isso, o projeto busca aplicar princípios de minimização de dados e controle de acesso conforme as responsabilidades de cada usuário.

Entre as proteções implementadas estão:

- Autenticação com senhas armazenadas em hash.
- Controle de acesso por perfil nas rotas.
- Restrição por responsável nos módulos de Acompanhamentos e Tarefas.
- Bloqueio de acesso de usuários desativados.
- Invalidação de sessões após desativação da conta ou redefinição de senha.
- Proteção CSRF nos formulários e requisições de alteração.
- Limitação de tentativas de login com Flask-Limiter.
- Configurações de cookies de sessão e páginas personalizadas para erros de acesso e segurança.

Foram realizados testes manuais de autenticação, gerenciamento de sessões, controle de acesso, IDOR, CSRF, XSS, SQL Injection e configurações de segurança. Os procedimentos e resultados estão documentados em `docs/testes/`.

Esses testes não substituem uma auditoria completa de segurança.

Alguns cuidados permanecem importantes:

- Evitar o registro de relatos íntimos, diagnósticos e informações desnecessárias.
- Utilizar dados fictícios nos testes de desenvolvimento.
- Manter credenciais e chaves fora do controle de versão.
- Substituir o armazenamento em memória do Flask-Limiter por uma solução adequada ao ambiente de produção.
- Definir procedimentos de backup, restauração, acesso e retenção de dados antes do uso real.

## Testes automatizados

O projeto possui uma suíte de testes automatizados desenvolvida com pytest, utilizando um banco SQLite temporário e independente do PostgreSQL empregado na aplicação. Essa separação permite executar os testes sem modificar os dados do ambiente de desenvolvimento ou da demonstração online.

Foram implementados **26 testes automatizados**, abrangendo:

- Autenticação, login e gerenciamento de sessões: 7 testes.
- Controle de acesso por perfil e proteção contra IDOR: 5 testes.
- Proteção CSRF: 3 testes.
- Operações de criação, edição, inativação e reativação de pessoas: 4 testes.
- Permissões de escrita: 3 testes.
- Fluxos de acompanhamentos, registros e tarefas: 4 testes.

Todos os 26 testes passaram na última execução registrada.

Para executar os testes localmente, instale as dependências de desenvolvimento:

```powershell
python -m pip install -r requirements-dev.txt
```

Depois execute:

```powershell
python -m pytest -v
```

Além dos testes automatizados, foram realizados testes manuais de segurança envolvendo XSS, SQL Injection, CSRF, autenticação, sessões, permissões e acesso indevido por alteração de identificadores. Os registros desses procedimentos estão disponíveis em `docs/testes/`.

A aprovação da suíte não representa cobertura completa do código nem substitui uma auditoria de segurança.

## Implantação e demonstração online

O SACP possui uma versão demonstrativa hospedada na plataforma Render, utilizando Gunicorn para execução da aplicação Flask e PostgreSQL como banco de dados.

A implantação é integrada ao repositório GitHub, permitindo publicar atualizações do projeto. As credenciais e configurações específicas da hospedagem são mantidas em variáveis de ambiente, fora do código-fonte.

A base demonstrativa contém registros fictícios de pessoas, acompanhamentos, tarefas e demais atividades, permitindo explorar as funcionalidades sem utilizar informações pastorais reais.

**Repositório:** [GitHub — SACP](https://github.com/juliareinke/SACP)

**Aplicação demonstrativa:** [Acessar o SACP](https://sacp-demo.onrender.com)

O acesso às funcionalidades exige autenticação. As contas utilizadas na avaliação são disponibilizadas individualmente, com permissões adequadas ao perfil de cada participante.

A hospedagem atual tem finalidade exclusivamente acadêmica e demonstrativa. Antes de qualquer utilização operacional, seriam necessárias avaliações adicionais de segurança, proteção de dados, disponibilidade e procedimentos de backup e recuperação.

## Considerações finais

O SACP foi desenvolvido como projeto acadêmico de extensão do curso de Engenharia de Software, com o objetivo de oferecer uma solução para a organização do acompanhamento e cuidado pastoral em comunidades cristãs.

O desenvolvimento envolveu levantamento de requisitos, modelagem de dados, implementação de funcionalidades, controle de acesso, testes de segurança e implantação de uma versão demonstrativa na nuvem.

Ao final do projeto, os módulos planejados para esta etapa foram implementados, com 26 testes automatizados aprovados, além de testes manuais de segurança e uma avaliação complementar de usabilidade.

A aplicação está disponível para demonstração com dados fictícios, representando o resultado do trabalho desenvolvido ao longo do período acadêmico.

O sistema não foi homologado para utilização operacional com dados reais, sendo necessária uma avaliação específica antes de uma eventual adoção institucional.
