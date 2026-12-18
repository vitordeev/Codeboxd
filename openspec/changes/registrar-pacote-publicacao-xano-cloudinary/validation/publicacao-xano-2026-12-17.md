# Publicação da cadeia Cloudinary de publicações no Xano (17/12/2026)

Aprovada pelo usuário em 17/12/2026 ("sim"), depois da prévia apresentada com as 7 operações.

## Estado antes

- Backup completo fora do repositório: `Codeboxd-backups/xano-cloudinary-posts-20261217/antes-preview.xs` (exportação `multidoc`, `env=false`, `records=false`). A publicação conferiu que o remoto era idêntico ao da prévia.
- `GET /post-image-capabilities` já respondia `uploads_enabled: true`: os dois gates do Xano (`CLOUDINARY_UPLOADS_ENABLED` e `CLOUDINARY_POST_IMAGES_CONTRACT_READY`) estavam ligados antes desta rodada. As imagens novas continuavam passando pelo Xano (com a marca "POWERED BY XANO") porque a flag local do app estava desligada.

## Prévia (`multidoc/dry-run`, `partial=true`, `delete=false`)

Primeira prévia com os 13 contratos da cadeia que diferiam na comparação textual: 7 contratos (`table/post`, `PostImages/queue_cleanup`, `create_post`, `update_post`, `post_image_uploads_POST`, `posts_POST`, `posts_id_PUT`) **não geraram operação**; a diferença era só de valores padrão que a exportação omite. `verify_resource`, `post_image_capabilities_GET`, `post_image_uploads_id_begin_POST` e `posts_id_DELETE` já estavam iguais.

A prévia apontou erro de sintaxe no repositório em `admin_post_image_cleanup_id_claim_POST.xs` e `admin_post_image_cleanup_id_result_POST.xs` (`Duplicate entry: if` dentro de `conditional`). Correção: o segundo `if` virou `elseif`. As condições são exclusivas (valores de enum), então o comportamento é o mesmo; o padrão `elseif` já é usado em `admin_users_GET.xs`.

Os três endpoints de limpeza já existiam no Xano com outro `guid` (versão antiga, reescrita com comentários). O patch usou o `guid` remoto para atualizar em vez de criar rota duplicada.

Prévia final, 7 operações, nenhuma exclusão ou truncamento:

1. tabela `post_image_asset`: atualização do schema;
2. campo `state`: valor `cleanup_claimed` acrescentado;
3. `GET post-image-uploads/{id}`: devolve `attempt_count`, `created_at`, `updated_at`, `retain_until`;
4. `GET admin/post-image-cleanup-candidates`: versão do repositório;
5. `GET admin/post-image-reconciliation-candidates`: criada;
6. `POST admin/post-image-cleanup/{id}/claim`: versão com `cleanup_claimed`;
7. `POST admin/post-image-cleanup/{id}/result`: versão com `deleted`/`absent` vinculados ao claim.

## Publicação e leitura independente

- `POST multidoc` (HTTP 200). Nova exportação: 0 documentos fora do patch alterados.
- Nova prévia do mesmo patch: tabela e as duas rotas novas/ampliadas sem operação (publicado = repositório). Os três endpoints de limpeza ainda acusam diferença apenas por um comentário de cabeçalho preservado pelo Xano e por um valor padrão omitido (`int post_id? = 0`); conferido por comparação de tokens.

## Teste de fumaça (navegador)

App desta branch em modo desenvolvimento local (o build de produção falhou duas vezes na pré-renderização por falta de memória da máquina; não é regressão do app), com `CLOUDINARY_UPLOADS_ENABLED=true` só no processo de teste, Xano real, conta real do usuário, Chrome via Playwright:

- imagem PNG 400×600 preparada ("Imagem carregada…"), post com texto marcado como teste técnico publicado ("Publicação salva.");
- imagem do post servida por `res.cloudinary.com` em `/codeboxd/posts/` (400 px), antes e depois de recarregar o feed;
- post excluído pela própria interface e ausente após recarga.

O asset do post excluído fica em `cleanup_pending` com retenção, para a limpeza supervisionada.

## Pendente

- 3.4: teste do claim com asset descartável e comparação de `updated_at` em ms; nenhuma limpeza real foi executada.

## Ativação no app do usuário (18/12/2026)

- `.env` principal conferido apenas nas linhas das flags: `CLOUDINARY_UPLOADS_ENABLED`, `CLOUDINARY_PROFILE_IMAGES_ENABLED` e `CLOUDINARY_MANUAL_COVERS_ENABLED` ligadas; nenhum outro valor foi lido.
- O usuário reiniciou o app e confirmou no navegador: imagem de post sem marca d'água do Xano; capa de obra manual enviada e servida por `res.cloudinary.com`.
- Limitação observada: o app do usuário roda uma branch anterior ao banner Cloudinary; nela o banner legado (gravado em disco) passa a ser recusado pelo `PUT /profile` publicado. O fluxo novo está na branch `feat/banner-cloudinary-20261217`, aceito no navegador em 17/12/2026.
