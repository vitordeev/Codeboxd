## Context

Seguir usa `user_follow` (`follows/{user_id}` PUT/DELETE). Mensagens usa `Messages/eligibility` (ativo + seguir mútuo), chamada ao abrir e ao enviar. A caixa de entrada lista conversas com mensagem.

## Decisions

- **Tabela `user_block`**: `blocker_id`, `blocked_id`, `created_at`, chave única pelo par (`blocker_id`, `blocked_id`) e índices por cada coluna. Ninguém bloqueia a si mesmo.
- **Bloquear (`PUT /blocks/{user_id}`)**: idempotente; na mesma transação remove `user_follow` nos dois sentidos. **Desbloquear (`DELETE`)**: idempotente; não recria o seguir.
- **Leitura (`GET /blocks`)**: devolve só os IDs que **a sessão** bloqueou. Não existe rota que revele quem bloqueou você; os efeitos de ter sido bloqueado aparecem como recusa genérica (403) ao seguir ou enviar.
- **Seguir**: `follows/{user_id}` PUT recusa (403) se houver bloqueio em qualquer sentido.
- **Mensagens**: `Messages/eligibility` ganha `blocked` (qualquer sentido) e `can_send` passa a exigir ausência de bloqueio; abrir conversa nova e enviar recusam com 403. A caixa de entrada de quem bloqueou omite a conversa; o outro continua vendo o histórico, sem envio.
- **Menu**: componente único `profile_actions(user_id, avatar…)` usando o popover do Radix (`rx.popover`), aberto por clique/toque e por teclado, e também ao passar o mouse no computador. Itens: Seguir/Deixar de seguir, Mensagem (abre/recupera a conversa) e Bloquear/Desbloquear com confirmação. Nunca para a própria conta nem para visitantes.

## Risks / Trade-offs

- Bloqueio não esconde posts no feed nesta versão (registrado como fora do escopo).
- Recusas por bloqueio usam a mesma mensagem genérica de permissão, para não revelar o bloqueio a quem foi bloqueado.
