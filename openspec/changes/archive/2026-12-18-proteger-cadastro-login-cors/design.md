## Decisions

- **Aceite**: `signup` recebe `bool terms_accepted` e `text terms_version`; precondição `terms_accepted == true`; grava `terms_version` e `terms_accepted_at = now`. Contas antigas ficam com os campos vazios (aceite na próxima versão, pós-entrega).
- **Limite de login**: campos `login_failed_attempts` e `login_locked_until` em `user`. Na falha, soma 1; ao chegar a 5, `login_locked_until = now + 900 s` (calculado em `var`, fora do `where`) e o contador zera. Durante o bloqueio responde a mesma "Invalid Credentials." (sem revelar). O sucesso zera. E-mail inexistente não cria estado.
- **CORS**: `cors_allowed_origins` em `rxconfig.py` lido de `REFLEX_DEPLOY_URL` quando definido, mais `http://localhost:3030`/`3000`. Sem a variável, o comportamento local não muda.
