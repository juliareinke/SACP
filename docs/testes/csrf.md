# SEC-05 — Testes de proteção CSRF

## Objetivo

Nesta etapa, testei se o SACP bloqueia operações quando o formulário é enviado sem o token CSRF ou com um token inválido. Fiz os testes no ambiente local, utilizando cadastros de teste.

## Testes realizados

### SEC-05.1 — Edição de pessoa sem token

Primeiro, abri o formulário de edição de uma pessoa e tentei retirar o campo `csrf_token` pelo inspetor do navegador. Na primeira tentativa, a alteração foi salva, mas depois conferi a requisição na aba *Network* e vi que o token ainda estava sendo enviado. Por isso, não considerei aquela tentativa como uma falha do sistema.

Repeti o teste removendo os campos `csrf_token` pelo console do navegador. Dessa vez, o SACP retornou **400 Bad Request**, com a mensagem de que o token estava ausente. O envio foi bloqueado.

**Resultado: aprovado.**

### SEC-05.2 — Conclusão de tarefa sem token

Abri uma tarefa pendente e retirei o campo `csrf_token` antes de clicar em **Concluir**. O sistema retornou **erro 400**, impedindo o processamento normal da solicitação.

**Resultado: aprovado.**

### SEC-05.3 — Edição de pessoa com token inválido

No formulário de edição, substituí o valor do campo `csrf_token` por `token-invalido` e tentei salvar uma alteração. O sistema rejeitou a requisição e exibiu a página de **erro 400**.

Esse teste confirmou que não basta enviar o campo: o valor do token também precisa ser válido.

**Resultado: aprovado.**

### SEC-05.4 — Inativação de pessoa sem token

Abri o cadastro de uma pessoa de teste, removi o campo `csrf_token` e cliquei em **Inativar**. O SACP bloqueou a solicitação com **erro 400**.

**Resultado: aprovado.**

## Ajuste realizado

Durante os testes, personalizei a página de erro CSRF, que antes utilizava a mensagem padrão do Flask. Criei o template `app/templates/errors/csrf.html` no mesmo estilo visual do SACP e adicionei o tratamento do `CSRFError` em `app/__init__.py`, mantendo o código HTTP 400.

Também ajustei o espaçamento interno do aviso para melhorar a apresentação da página.

## Revisão da configuração

Conferi o arquivo `app/__init__.py` e verifiquei que a aplicação inicializa a extensão `CSRFProtect` com `csrf.init_app(app)`. A configuração `WTF_CSRF_ENABLED` também foi consultada na aplicação e apresentou o valor `True`.

Essa configuração aplica a proteção global às requisições que alteram dados, desde que não tenham sido criadas exceções em outras partes do projeto.

## Conclusão

Os quatro testes realizados foram bloqueados conforme esperado. A proteção CSRF funcionou nos formulários e operações avaliados, e o sistema passou a exibir uma página de erro personalizada quando recebe uma solicitação inválida.
