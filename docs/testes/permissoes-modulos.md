# SEC-09 — Testes de permissões dos módulos

Nesta etapa, conferi as permissões de acesso aos módulos de Pequenos Grupos, Discipulado, Escola Bíblica Dominical (EBD) e Pedidos de Oração. Fiz os testes com as contas de recepção e líder, tentando abrir as páginas normalmente e também acessando endereços diretamente.

## SEC-09.1 — Acesso às listagens

Primeiro, entrei com a conta de recepção e tentei abrir as listagens dos quatro módulos. Todas retornaram **403 — Acesso negado**, como esperado.

Depois, repeti com a conta de líder. Consegui consultar Pequenos Grupos, Discipulado e EBD, mas a listagem de Pedidos de Oração retornou **403**.

**Resultado:** as oito verificações tiveram o comportamento esperado.

## SEC-09.2 — Acesso direto aos detalhes

Abri registros dos quatro módulos como administrador e copiei os endereços das páginas de detalhes. Depois, tentei acessar esses mesmos endereços com a conta de recepção.

Os detalhes de Pequenos Grupos, Discipulado, EBD e Pedidos de Oração retornaram **403**. Também tentei abrir um Pedido de Oração com a conta de líder e recebi **403**.

**Resultado:** os cinco acessos indevidos foram bloqueados.

## SEC-09.3 — Acesso às páginas de edição

Como administrador, copiei os endereços de edição de um Pequeno Grupo, de um Discipulado e de uma turma de EBD. Em seguida, tentei abri-los diretamente com a conta de líder.

As três páginas retornaram **403**, mesmo acessando os endereços diretamente.

**Resultado:** o líder não conseguiu abrir as páginas de edição desses módulos.

## SEC-09.4 — Tentativas de alteração por POST

Além de testar as páginas de edição, quis conferir se o servidor também bloquearia o envio de requisições de alteração. Com a conta de líder, enviei requisições `POST` para as rotas de edição de Pequenos Grupos, Discipulado e EBD, incluindo um token CSRF válido e sem enviar dados de alteração.

As três requisições retornaram **403**.

**Resultado:** as tentativas de POST foram bloqueadas por falta de permissão, mesmo com o token CSRF válido.

## SEC-09.5 — Informações no perfil de Pessoas

Por último, conferi visualmente a página de detalhes de uma pessoa usando os perfis de recepção e líder. Na recepção, as informações de comunidade e cuidado pastoral não apareceram. No perfil de líder, as informações de Pequeno Grupo, Discipulado e EBD ficaram disponíveis para consulta, sem mostrar Pedidos de Oração nem opções de gerenciamento desses módulos.

**Resultado:** a conferência visual apresentou o comportamento esperado.

## Conclusão

Não encontrei problemas de permissão nos cenários testados nesta etapa. As listagens, os detalhes e as páginas de edição respeitaram os acessos definidos para recepção e líder. Também confirmei que as três tentativas de edição por `POST` retornaram 403.

Não foi necessário alterar o código durante o SEC-09. As regras testadas para Pequenos Grupos, Discipulado e EBD são de consulta por perfil; o filtro individual por responsável implementado anteriormente continua específico de Acompanhamentos e Tarefas.
