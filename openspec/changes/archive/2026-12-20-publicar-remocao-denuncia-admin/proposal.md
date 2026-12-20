## Por quê

Na limpeza pré-lançamento de 20/12/2026, o usuário aprovou apagar os 8 posts de contas de teste. Para apagar post de outra pessoa, o app usa a rota de admin `POST admin/reports/{id}/remove-target`, mas ela **nunca foi publicada no Xano**. A comparação de 17/12 já a listava entre as rotas ausentes. Por isso o botão "Remover" das denúncias no painel admin também falha no site publicado (404).

## O que muda

- Publicar no Xano a rota `admin/reports/{id}/remove-target`, já presente no repositório, sem alterar o arquivo. Ela exige admin ativo, remove o alvo (post com comentários e curtidas, comentário, avaliação ou obra oculta), manda a imagem do post para a fila de limpeza do Cloudinary, resolve a denúncia e grava um `event_log`.
- Usar a rota para remover os 8 posts de teste (denúncias 28 a 35, criadas para isso).

Fora do escopo: as demais rotas ausentes listadas em 17/12 e mudanças no painel admin.

## Capacidades

### Capacidades modificadas

- `content-moderation`: a remoção de conteúdo denunciado funciona no ambiente publicado.

## Impacto

Um documento novo no Xano, sem mudar nenhum documento existente. Remoção permanente de 8 posts de contas de teste, com backup prévio.
