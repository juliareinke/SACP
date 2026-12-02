# SEC-06 — Testes de XSS

## Objetivo

Verificar se os textos cadastrados no SACP são exibidos como texto comum, sem que o navegador execute códigos inseridos nos campos.

## Testes realizados

### SEC-06.1 — Observação de acompanhamento

Editei um acompanhamento fictício e coloquei no campo de observação o texto:

```html
<img src=x onerror=alert('XSS')>
```

Depois de salvar e abrir o acompanhamento, o conteúdo apareceu literalmente na página, sem executar o alerta.

**Resultado: aprovado.**

### SEC-06.2 — Registro na linha do tempo

Criei um registro em um acompanhamento fictício e coloquei na observação:

```html
<svg onload=alert('XSS')>
```

O texto foi salvo e apareceu literalmente na linha do tempo, sem executar o código.

**Resultado: aprovado.**

### SEC-06.3 — Título de tarefa

Cadastrei uma tarefa fictícia usando o código abaixo no título:

```html
<img src=x onerror=alert('XSS')>
```

Ao visualizar a tarefa, o conteúdo foi mostrado como texto, sem abrir o alerta.

**Resultado: aprovado.**

### SEC-06.4 — Nome de pessoa

Cadastrei uma pessoa fictícia com o mesmo código no campo de nome. O nome apareceu literalmente nas telas verificadas, sem execução de JavaScript.

**Resultado: aprovado.**

### SEC-06.5 — Revisão do código

Fiz uma busca nos arquivos `.html`, `.py` e `.js` do projeto por construções que poderiam exigir atenção na exibição de conteúdo, incluindo `|safe`, `Markup(`, `autoescape=False`, `render_template_string`, `.innerHTML =` e `.insertAdjacentHTML(`.

A pesquisa não encontrou nenhuma ocorrência desses padrões.

**Resultado: nenhuma ocorrência encontrada na busca realizada.**

## Conclusão

Nos quatro testes de entrada e exibição de texto, o SACP mostrou os códigos literalmente, sem executá-los. A busca pelos padrões selecionados no código também não retornou resultados. Não foi identificada uma vulnerabilidade de XSS nesses cenários.

Os resultados se referem aos campos e às páginas testadas; não significam que todas as possíveis formas de XSS foram descartadas.
