# SACP — Sistema de Acompanhamento e Cuidado Pastoral

**A web application for managing pastoral care, follow-ups, tasks, and community engagement.**

O **SACP** é uma aplicação web desenvolvida para apoiar a organização do cuidado pastoral em comunidades cristãs. Seu propósito é centralizar informações administrativas sobre pessoas, contatos, acompanhamentos e atividades, facilitando a continuidade do cuidado e a colaboração entre responsáveis.

O sistema foi pensado para substituir controles dispersos em anotações e mensagens, sem se tornar um repositório de aconselhamentos ou informações íntimas.

> **Status:** projeto acadêmico em desenvolvimento. Os módulos principais estão implementados e passaram por testes manuais de segurança. Ainda estão pendentes os testes automatizados, a validação geral de funcionamento e a preparação do ambiente de produção. **O sistema ainda não é indicado para uso em produção com dados reais.**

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
- **Limitação de requisições:** Flask-Limiter.
- **Migrações:** Flask-Migrate / Alembic.
- **Frontend:** HTML, CSS, Jinja2 e JavaScript.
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
├── .env.example         # Exemplo das variáveis de ambiente
├── config.py            # Configurações da aplicação
├── requirements.txt     # Dependências Python
└── run.py               # Inicialização local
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
DATABASE_URL=postgresql+psycopg://USUARIO:SENHA@localhost:5433/NOME_DO_BANCO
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
- Utilizar HTTPS antes de qualquer implantação, habilitando `SESSION_COOKIE_SECURE`.
- Substituir o armazenamento em memória do Flask-Limiter por uma solução adequada ao ambiente de produção.
- Definir procedimentos de backup, restauração, acesso e retenção de dados antes do uso real.

## Próximas etapas

- Implementação de testes automatizados com pytest, utilizando ambiente e banco de testes separados.
- Testes funcionais integrados e revisão das regras de negócio.
- Simulação do fluxo completo de atendimento, acompanhamento e tarefas.
- Revisão de instalação, backup e restauração do banco de dados.
- Ajustes finais de usabilidade e responsividade.
- Validação do sistema com responsáveis pelo cuidado pastoral.
- Organização da documentação técnica e preparação da entrega acadêmica.

Entre as possíveis ampliações futuras estão o cadastro de famílias, o aprimoramento do fluxo de visitantes e um módulo de ação social.

## Sobre o projeto

Projeto acadêmico de extensão na área de Engenharia de Software, voltado à aplicação prática de levantamento de requisitos, modelagem de dados, desenvolvimento web, autenticação, autorização e testes em um contexto comunitário real.

O sistema possui estrutura e terminologia genéricas, de modo que possa ser adaptado a diferentes comunidades.
