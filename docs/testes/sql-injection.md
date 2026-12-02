# SEC-07 — Testes de SQL Injection

## Objetivo

Nesta etapa, testei se os campos de busca e filtros do SACP permitem alterar o funcionamento das consultas ao banco de dados ao receber textos com comandos SQL. Também fiz uma busca no código para conferir como as consultas são construídas.

## Testes realizados

### SEC-07.1 — Busca por nome em Pessoas

Acessei a listagem de Pessoas como administrador e inseri o seguinte texto no campo de busca:

```text
' OR '1'='1
```

Ao pesquisar, o SACP exibiu a mensagem de que nenhuma pessoa foi encontrada. O texto não fez a consulta retornar todos os cadastros e não houve erro no sistema.

**Resultado: aprovado no cenário testado.**

### SEC-07.2 — Filtro de situação pela URL

Depois, alterei diretamente o parâmetro `situacao` na URL da listagem de Pessoas, utilizando:

```text
/pessoas/?situacao=%27%20OR%20%271%27%3D%271
```

O sistema novamente não encontrou nenhum cadastro. A tentativa não alterou o resultado da consulta para mostrar todas as pessoas e não provocou erro no banco.

**Resultado: aprovado no cenário testado.**

### SEC-07.3 — Revisão das consultas no código

Pesquisei nos arquivos Python da pasta `app` por possíveis comandos SQL escritos diretamente no código, como `SELECT`, `INSERT`, `UPDATE`, `DELETE`, além de chamadas como `text(` e `cursor(`.

A busca retornou várias ocorrências de `db.select(...)`, que são consultas construídas com SQLAlchemy. Não encontrei consultas SQL manuais nos resultados dessa primeira pesquisa.

**Resultado: nenhuma consulta manual identificada nos resultados.**

### SEC-07.4 — Busca mais específica por SQL direto

Fiz outra pesquisa nos arquivos Python, desta vez procurando especificamente chamadas como `text(`, `exec_driver_sql(`, `cursor(`, `literal_column(` e `from_statement(`.

Dessa vez, o comando não retornou nenhuma ocorrência.

**Resultado: nenhuma ocorrência encontrada.**

## Conclusão

Nos dois testes manuais, o SACP tratou as entradas como valores de busca ou filtro, sem executar a condição SQL inserida. As buscas no código também não identificaram os padrões selecionados de execução direta de SQL.

Não identifiquei vulnerabilidade de SQL Injection nos cenários avaliados. Isso não significa que todas as consultas do projeto foram verificadas, mas os resultados são compatíveis com o uso das consultas parametrizadas do SQLAlchemy que já utilizamos no SACP.
