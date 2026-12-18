## Why

Em 18/12/2026 o usuário pediu que, ao passar o mouse ou clicar na foto de perfil de outro membro, apareça um menu com **Seguir, Bloquear e Mensagem**, no estilo dos apps de conversa. O app não tem bloqueio de usuários: a política de mensagens (17/12) usava "deixar de seguir" no lugar. O usuário escolheu bloqueio completo agora, antes do lançamento.

## What Changes

- Bloqueio de membros no Xano: quem bloqueia desfaz o seguir nos dois sentidos; enquanto o bloqueio existir, nenhum dos dois pode seguir o outro nem abrir conversa ou enviar mensagem. Desbloquear não restaura o seguir.
- Mensagens: a conversa com alguém que você bloqueou sai da sua caixa de entrada; os dois perdem o envio. O histórico não é apagado.
- Menu da foto de perfil (Seguir/Deixar de seguir, Bloquear/Desbloquear, Mensagem) ao passar o mouse ou clicar, nos posts do feed, na comunidade e listas de seguidores, no topo do perfil de outro membro e no cabeçalho da conversa. Não aparece na própria foto nem para visitantes.
- Bloquear pede confirmação; o estado do bloqueio aparece no perfil da pessoa, com a opção de desbloquear.

## Capabilities

### New Capabilities

### Modified Capabilities
- `social-connections`: bloqueio de membros e menu de ações da foto de perfil.

## Impact

- Xano: nova tabela `user_block`; rotas `GET /blocks`, `PUT /blocks/{user_id}`, `DELETE /blocks/{user_id}`; `follows/{user_id}` PUT recusa seguir com bloqueio; função `Messages/eligibility` e rotas de conversa passam a considerar o bloqueio; caixa de entrada oculta conversas com quem você bloqueou.
- Reflex: estado de bloqueio, componente de menu da foto, páginas do feed, comunidade, perfil e mensagens.
- Fora do escopo: esconder posts/comentários de quem você bloqueou no feed (evolução futura).
