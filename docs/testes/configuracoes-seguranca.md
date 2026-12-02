# SEC-08 — Configurações de segurança

Nesta etapa, revisei algumas configurações de segurança do SACP e testei o bloqueio de tentativas repetidas de login. Os testes foram realizados no ambiente local.

## SEC-08.1 — Cookies e sessões

Primeiro, consultei as configurações carregadas pelo Flask. Verifiquei que `DEBUG` e `TESTING` estavam desativados, `SESSION_COOKIE_HTTPONLY` estava ativado, o CSRF estava habilitado e a `SECRET_KEY` estava configurada.

Identifiquei dois pontos para melhorar: `SESSION_COOKIE_SAMESITE` não estava definido e `PERMANENT_SESSION_LIFETIME` mantinha o valor padrão de 31 dias.

No `config.py`, defini `SESSION_COOKIE_SAMESITE = "Lax"` e alterei `PERMANENT_SESSION_LIFETIME` para 8 horas. Mantive `SESSION_COOKIE_SECURE = False` porque o sistema ainda está sendo executado localmente por HTTP. Essa opção precisará ser ativada quando o acesso ocorrer por HTTPS.

Após reiniciar a aplicação, consultei novamente as configurações e confirmei os valores `Lax` e `8:00:00`.

**Resultado:** configurações revisadas e alterações confirmadas no ambiente local.

## SEC-08.2 — Tentativas repetidas de login

Ao revisar `app/routes/auth.py`, percebi que a autenticação verificava corretamente o usuário, a senha e o status da conta, mas não limitava o número de tentativas de login.

Instalei e configurei o Flask-Limiter, adicionando dois limites para requisições `POST` de login: **5 por minuto** e **20 por hora**, por endereço IP. Para os testes locais, usei o armazenamento `memory://`.

Em uma janela anônima, fiz várias tentativas com credenciais fictícias. Depois de atingir o limite por minuto, o sistema passou a responder com **429 — Too Many Requests**, impedindo novas tentativas naquele intervalo.

Também criei uma página personalizada para o erro 429, seguindo o visual das outras páginas de erro do SACP. Repeti o teste e confirmei que a mensagem personalizada apareceu corretamente.

**Resultado:** o limite de 5 tentativas por minuto e a página personalizada foram validados. O limite de 20 por hora foi configurado, mas não testado separadamente.

## Conclusão

Concluí a revisão e os testes locais desta etapa. Ajustei as configurações de sessão e implementei uma proteção inicial contra tentativas repetidas de login, com uma página de erro adequada ao sistema.

As verificações não representam uma validação de produção: o armazenamento do limitador ainda está em memória e o sistema ainda utiliza HTTP local, sem a configuração definitiva de HTTPS.
