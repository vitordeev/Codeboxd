# Publicação no Xano e teste de API — 18/12/2026

- Suíte completa com serviços reais desligados: 933 testes OK (23 novos em `tests/test_member_blocks.py`).
- App em execução (modo dev, `localhost:3030`) recompilou o feed, a comunidade, o perfil e as mensagens sem erro; `/feed` 200. Um `VarTypeError` apareceu no log durante uma recarga intermediária da edição e não se repetiu nas compilações seguintes.
- Backup do workspace antes da prévia e da aplicação, fora do repositório. Prévia: 4 criações (`user_block`, `GET /blocks`, `PUT /blocks/{user_id}`, `DELETE /blocks/{user_id}`) e 5 atualizações (`Messages/eligibility`, `follows/{user_id}` PUT, `conversations` POST/GET, envio de mensagem). Aplicação com 0 outros documentos alterados; diferenças restantes só de exportação (ordem de `output`, `metadata: true` padrão).
- API com a conta do usuário, sem bloquear ninguém: `GET /blocks` → `{blocked_ids: []}`; `PUT /blocks/14` (si mesmo) → 400; `DELETE /blocks/999999` → 200 idempotente (`blocked: false`); `GET /conversations` → 200.
- Pendente: bloquear/desbloquear de verdade com duas contas e o menu em navegador (3.3).
