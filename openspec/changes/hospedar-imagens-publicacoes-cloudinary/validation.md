# Preparação Cloudinary — 10/11/2026

## Entrega desta rodada

- `.venv/Scripts/python.exe` disponível; `pip check` retornou “No broken requirements found”. httpx/python-dotenv já existentes; nenhuma dependência instalada ou requisito alterado.
- Criadas somente variáveis ausentes no `.env` privado: CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET e CLOUDINARY_UPLOADS_ENABLED=false. Verificações booleanas confirmaram campos presentes e flag false; nenhum valor secreto impresso. Exemplos vazios em .env.example.
- Adaptador server-side `services/cloudinary_uploads.py` pronto: assinatura SHA-256 dos campos ordenados, public_id exclusivo por proprietário, overwrite=false, arquivo multipart, limite 5MB e tipos aceitos, timeout sem retry/redirect e erros sanitizados. Configuração desativada/incompleta falha antes da rede. Representação da configuração oculta key/secret; retorno limitado aos metadados validados de asset e URL HTTPS da conta Cloudinary esperada.
- Adaptador não é chamado por SocialState nesta rodada. Fluxo atual de publicação não alterado. Sem esquema/endpoints Xano publicados ou uploads reais.

## Verificações

- `.venv/Scripts/python.exe -B -m unittest discover -s tests -p test_cloudinary_uploads.py -q`: 7 testes passaram, com transporte HTTP simulado. Cobertura de assinatura/transporte sem envio do secret, configuração ausente/desativada, proprietário/tamanho/tipo inválidos, falha de rede, erros do provedor sem retry, JSON inválido e URLs/metadados não confiáveis.
- `.venv/Scripts/python.exe -B -m unittest discover -s tests -p test_uploads.py -q`: 4 regressões do transporte atual passaram.
- `git check-ignore .env`: `.env`, confirmando exclusão do arquivo privado.
- `openspec validate hospedar-imagens-publicacoes-cloudinary --type change` e `git diff --check`: aprovados.
- `.venv/Scripts/python.exe -B tools/check_staged_secrets.py`: aprovado, mas **zero arquivos no índice**. Não há validação dos arquivos ainda não adicionados nem dos commits anteriores; executar novamente após preparar o commit. `git status --short` mostrou modificações e arquivos novos sem staging; nenhum commit/push realizado pelo agente.

## Pendências e limites

Conta/credenciais ainda em criação. Não comprovado upload Cloudinary, recebimento/exclusão de asset, feed sem marca ou contrato Xano para URL/IDs. Tarefas 2.1/2.2 abertas: detalhar/publicar contrato aditivo após backup/prévia e integrar criação/edição/exclusão/compensação, preservar imagens legadas e fazer ensaio real com limpeza antes da ativação.

Assinatura e API conferidas na [documentação oficial](https://cloudinary.com/documentation/authentication_signatures). Configuração do usuário em [setup.md](setup.md). Execução local continua com .venv, sem Docker. Nenhum envio de mensagem, conta remota criada ou dado externo modificado nesta preparação.

## Retomada e publicação de contratos — 2026-11-29

- Branch `task/cloudinary-imagens-20261129`, HEAD `0a5cdc4`, baseada exatamente em `origin/develop`; essa base contém `0a09e7b` e `assets/catalog-rail-drag.js`.
- Antes da publicação, backup dos contratos remotos atuais: `.local/cloudinary-xano-rollback-2026-11-29/posts.xs` e `posts_id.xs`; GUIDs/hashes no `manifest.json`. Pré-flight e leituras pós-publicação no mesmo diretório.
- Workspace `<id-sanitizado>`, branch `v1`, grupo `Codeboxd`. Dependências requeridas existem: `Security/require_current_session`, funções `PostImages/create_post`, `PostImages/update_post`, `PostImages/verify_resource`, `PostImages/queue_cleanup` e tabelas `post`, `post_image_asset`. Os nomes dos campos Cloudinary requeridos estão no schema remoto. A comparação considerou a canonicalização do Xano para parâmetros opcionais/defaults.
- `POST /posts` (GUID `pyzcTfQxoALUmuvA6thVWWqcda8`): dry-run isolado apontou somente atualização do endpoint, sem avisos/registros/ambiente; publicado individualmente; GET de multidoc confirmou GUID, campos legados e de reserva, chamada `PostImages/create_post` e caminho `storage.create_image`.
- `PUT /posts/{id}` (GUID `qe--qlzGinsokmakSyTWuKE18eo`): dry-run isolado apontou somente atualização do endpoint, sem avisos/registros/ambiente; publicado depois da leitura de POST; GET de multidoc confirmou GUID, campos legados e novos, ações keep/replace/remove, revisão, chamada `PostImages/update_post` e caminho `storage.create_image`.
- Nenhuma outra rota/função/schema/dado/ambiente foi publicado. Os contratos remotos ainda mantêm compatibilidade estrutural com `image_upload`; os testes locais simulados cobrem create/edit multipart e sem anexo. Não houve teste de escrita HTTP no Xano ou navegador, nem upload Cloudinary de post. As flags continuam false em `.env.example`; não alterei `.env`. A rotina de metadados autenticada carregou a credencial existente em memória para as chamadas Xano, mas nenhum valor foi impresso, copiado para um arquivo ou registrado nas evidências.
- Testes direcionados: 82 passaram. `reflex compile --dry`: passou. Suíte completa: 802 testes; falhas/erro apenas nos três casos já reportados na develop: `test_admin_report_contracts`, `test_discovery` e `test_prepare_homologation`. Detalhes e roteiro browser em `tasks.md`.

## Evidência complementar - campo de moderação dos posts (2026-11-30)

- A pedido do usuário, no workspace Xano `147717`, branch live `v1`, foi aplicada somente a alteração da tabela `media` para adicionar `moderation_hidden` como booleano opcional, a partir da prévia isolada salva. Nenhum endpoint foi incluído no payload e nenhum registro foi atualizado.
- A leitura de volta confirmou o campo no schema. A exportação Xano normalizou a declaração para `bool moderation_hidden?`; os metadados retornaram `default` vazio, portanto o default `false` para futuras inserções não ficou confirmado independentemente.
- Leitura completa confirmou 45/45 registros existentes com `moderation_hidden=false`, zero `true`, zero nulos e zero valores ausentes. Não há preenchimento pendente para os registros existentes.
- O dry-run salvo listou somente operações sobre a mesma tabela `media` (`update` do schema e `add_field` para `moderation_hidden`), sem avisos, dados ou ambiente. Backup anterior e schema de leitura posterior estão em `.local/cloudinary-xano-rollback-2026-11-29/media-schema-pre-moderation-hidden.xs` e `media-schema-post-moderation-hidden.xs`; a prévia está em `moderation-hidden-schema-preview.json`.
- Essa alteração habilita a precondição de moderação já presente nos contratos POST/PUT de posts, mas não valida o fluxo no navegador. Não marcar tarefas de upload Cloudinary como concluídas com base nesta evidência.

### Roteiro manual pendente - combinações de post e edição

Use uma conta e obras de teste. Mantenha `CLOUDINARY_UPLOADS_ENABLED=false` para validar o caminho legado; reinicie o Reflex depois de confirmar a flag. Não altere flags remotas.

1. Crie um post somente com texto, sem obra e sem imagem. Esperado: salvamento concluído e post visível no feed.
2. Edite esse post alterando o texto, ainda sem obra e sem imagem. Esperado: atualização concluída, sem erro de associação.
3. Crie um post com uma obra visível selecionada e sem imagem. Esperado: salvamento concluído; `media_id` identifica a obra e o post aparece no feed.
4. Edite esse post alterando o texto e mantendo a obra, sem imagem. Esperado: atualização concluída e associação preservada.
5. Crie um post com imagem descartável e sem obra. Esperado: fluxo legado multipart com `image_upload`, salvamento concluído e imagem visível.
6. Edite esse post alterando o texto sem selecionar outra imagem. Esperado: atualização concluída e imagem existente preservada.
7. Recarregue o feed e confirme os três posts e as edições. Se qualquer operação falhar, anote endpoint, status e mensagem sanitizada; não repita criações sem verificar se o post já foi salvo.

Validação remota de schema concluída; validação de escrita e edição no navegador ainda pendente. Não houve upload de imagem pelo agente.

## Correção do envelope GET /feed (2026-11-30)

- Diagnóstico: o log informado pelo usuário mostrou HTTP 200 com a chave de primeiro nível `public_rows`. O contrato publicado no workspace `<id-sanitizado>`, branch `v1`, responde como `{public_rows: $public_rows}`; o `feed_GET.xs` local responde diretamente com `$public_rows`. `rows()` aceita lista ou `{items: [...]}`, e não reconhecia o envelope publicado.
- Histórico: `public_rows` foi introduzido em `xano/api/codeboxd/feed_GET.xs` pelo commit `34f5f62a` (20/11/2026 13:49 -03), na projeção que remove `image_asset_record_id`. A forma publicada `{public_rows: ...}` não apareceu no histórico Git local. Busca em refs locais/remotas não encontrou tratamento desse envelope em `Codeboxd_main` de outra branch.
- Correção local: `_refresh_posts()` agora desembrulha apenas um dict cuja única chave seja `public_rows` e cujo valor seja lista; demais formatos continuam passando ao validador anterior e são rejeitados quando inválidos. O endpoint Xano não foi alterado.
- Testes: `python -m unittest tests.test_feed_response_formats tests.test_social tests.test_feed_navigation_performance tests.test_follow_feed_list_status -q` — 71 testes passaram. Os casos novos cobrem lista direta, `{items: [...]}`, `{public_rows: [...]}` exclusivo e objetos malformados.
- Compilação: `.venv/Scripts/python.exe -m reflex compile --dry` — passou.
- Instrumentação temporária em `services/api.py` revertida; o arquivo ficou sem diff. Xano permaneceu sem alterações. Teste no navegador ainda pendente com o usuário.

## Resultado parcial de navegador informado pelo usuário - 2026-11-30

- Com `CLOUDINARY_UPLOADS_ENABLED=false`, criar post com imagem passou; a imagem recebeu a marca d'água do Xano, como esperado no caminho multipart legado.
- Os resultados de criar com a flag ligada e editar mantendo/substituindo a imagem não foram fornecidos: os campos continham placeholders. Permanecem sem confirmação e a tarefa de aceite de navegador segue aberta.
- Esta evidência é exclusivamente do navegador e foi informada pelo usuário; não representa nova validação local, do Cloudinary ou do Xano. Nenhuma flag/rota/dado foi alterado nesta rodada.

### Status da validação do navegador - 2026-11-30

A change de imagens de publicações permanece aberta. Os resultados desta rodada foram de avatar/capas e não acrescentam validação para criação com `CLOUDINARY_UPLOADS_ENABLED=true` nem para edição de publicações.

### Resultado atualizado de navegador informado pelo usuário - 2026-11-30

- **PASSOU:** com `CLOUDINARY_UPLOADS_ENABLED=false`, o usuário criou no navegador um post com obra associada e imagem. O post foi criado e exibiu a marca `Powered by Xano`, esperada no transporte multipart legado.
- **PASSOU:** o feed voltou a carregar no navegador após a correção local do formato `public_rows`.
- **NÃO TESTADO:** criação com `CLOUDINARY_UPLOADS_ENABLED=true`, edição preservando a imagem e edição substituindo a imagem. A tarefa 2.2.2 permanece aberta; este relato não valida Cloudinary/CDN, edição ou limpeza de assets.

## Implementação local e aceite para arquivamento — 2026-11-30

### Comprovado localmente

- `Codeboxd_main/services/post_image_flow.py` relê reserva fora do estado `reserved`, vincula a consulta à chave da operação e impede novo upload quando o journal está `cleanup_claimed`. Reserva `reconciliation_required` é recuperada por leitura no provedor; se o recurso não existe, a UI recebe erro explícito para reabrir o editor, sem concluir falsamente a publicação.
- `Codeboxd_main/services/cloudinary_uploads.py` trata HTTP 404 na leitura autenticada de um candidato de reconciliação como `absent`, sem enviar `destroy`; recursos encontrados ainda passam por validação de identidade/URL/metadados antes da chamada destrutiva.
- `tools/post_image_cleanup_preflight.py` lê os candidatos expirados e os candidatos de reconciliação em endpoints administrativos separados, limita a soma do lote a dez, rejeita referências e reservas com menos de 24 horas e vincula a prévia à leitura fresca.
- `tools/post_image_cleanup_executor.py` inclui os candidatos de reconciliação no claim com timestamp em milissegundos, exige estado `cleanup_claimed`, trata `absent` como resultado terminal já ausente e não repete chamadas de escrita após resultado ambíguo.
- Contratos e schema locais: `xano/table/post_image_asset.xs` inclui `cleanup_claimed`; `xano/api/codeboxd/post_image_uploads_id_GET.xs` fornece metadados operacionais sem expor `last_error_code`; novos/atualizados contratos locais são `admin_post_image_reconciliation_candidates_GET.xs`, `admin_post_image_cleanup_id_claim_POST.xs` e `admin_post_image_cleanup_id_result_POST.xs`. O verificador `PostImages/verify_resource` não permite `cleanup_claimed` para commit, evitando anexar um asset enquanto há claim de limpeza.
- Flags de exemplo foram verificadas somente em `.env.example`: `CLOUDINARY_UPLOADS_ENABLED=false` e `CLOUDINARY_POST_IMAGES_CONTRACT_READY=false`. O `.env` não foi aberto; seus valores atuais não foram verificados.
- Testes direcionados: 91 aprovados nos módulos de flow, reservations, contracts Xano estáticos, cleanup preflight/executor e Cloudinary, incluindo capacidades incompatíveis, falha entre upload e commit, substituição/remoção, referência ativa, candidato órfão sem metadados, prévia envelhecida, ausência confirmada, falha ambígua sem retry e hash de claim.
- O teste do envelope do feed permanece em `tests/test_feed_response_formats.py`; `_refresh_posts()` aceita lista direta, `{items: [...]}` ou objeto com chave única `{public_rows: [...]}` e rejeita formatos malformados.

### Xano, Cloudinary e navegador — não verificados nesta etapa

- Nenhum endpoint, função, schema, flag ou dado foi alterado no Xano remoto. A publicação anteriormente registrada de `POST /posts` e `PUT /posts/{id}` não cobre os novos diffs locais do schema/journal e dos contratos administrativos de reconciliação. Pendentes de publicação e leitura independente: tabela `post_image_asset` atualizada, `GET /admin/post-image-reconciliation-candidates`, `POST /admin/post-image-cleanup/{id}/claim` e `POST /admin/post-image-cleanup/{id}/result`.
- Nenhuma chamada ao Cloudinary nem exclusão física foi executada nesta etapa.
- O usuário já confirmou no navegador criação multipart legada com flag false e feed funcional com envelope `public_rows`. Criação com flag ligada e edição preservando/substituindo imagem continuam sem teste.
- **Não verificado em navegador/Xano, aceito pelo usuário para arquivamento:** o usuário autorizou arquivar esta change apesar da falta de publicação dos contratos de reconciliação, execução ponta a ponta, criação com flag ligada e testes de edição em navegador. A flag global de post foi mantida false em `.env.example`; não foi ligada remotamente.

### Suíte e compilação desta rodada

- Testes focados: `.venv/Scripts/python.exe -m unittest tests.test_post_image_flow tests.test_post_image_cleanup_preflight tests.test_post_image_cleanup_executor tests.test_post_image_backend_contracts tests.test_post_image_reservations tests.test_cloudinary_uploads tests.test_feed_response_formats -q` — 95 aprovados.
- Suíte completa: `.venv/Scripts/python.exe -m unittest discover -s tests -q` — 815 executados; seguem 3 falhas conhecidas antes desta alteração: `test_admin_report_contracts`, `test_discovery` e `test_prepare_homologation`. Não foram corrigidas por estarem fora do escopo. A asserção de inventário de sessão foi atualizada de 52 para 53 endpoints pelo novo GET administrativo e passou.
- Reflex: `.venv/Scripts/python.exe -m reflex compile --dry` — compilação concluída com sucesso.
- OpenSpec: `openspec validate` das duas changes passou antes do arquivamento; `git diff --check` também passou (apenas avisos do Git sobre conversão LF/CRLF).
- Sem chamadas ou mutações remotas: Xano, Cloudinary e navegador não foram acessados nesta etapa.

## Adendo documental — checklist de publicação e risco de reconciliação (2026-11-30)

Esta nota complementa o histórico sem substituir evidências anteriores. Nenhum endpoint, schema, flag, dado ou arquivo `.env` foi alterado ou lido nesta atualização.

### Contratos que exigem publicação/readback confirmado

A versão local de `xano/api/codeboxd/post_image_uploads_id_GET.xs` expõe metadados operacionais (`attempt_count`, `created_at`, `updated_at` e `retain_until`) sem expor `last_error_code`. O estado remoto desta versão não está confirmado; inclua-a na comparação de leitura e publique-a se estiver ausente ou divergente. Permanecem também como pendentes conforme o registro anterior: schema atualizado `post_image_asset`, `GET /admin/post-image-reconciliation-candidates`, `POST /admin/post-image-cleanup/{id}/claim` e `POST /admin/post-image-cleanup/{id}/result`.

### Risco aberto: comparação de `updated_at`

O executor envia `updated_at` como inteiro em milissegundos; o endpoint claim compara esse valor com o campo timestamp do Xano. Os testes locais confirmam o valor enviado, mas não comprovam a coerção/comparação no runtime Xano. Teste manual exigido: **"no painel do Xano, executar o claim com um asset de teste e confirmar que a comparação aceita o valor; se não aceitar, não rodar limpeza real"**. Use apenas um asset descartável. Uma falha deve interromper a limpeza; não tente contorná-la alterando o contrato ou o registro sem revisão.

### Checklist final para aplicação manual no Xano

Alvo indicado pelos registros: workspace `<id-sanitizado>`, branch `v1`, grupo `Codeboxd`. Para itens historicamente publicados, faça leitura de volta e só publique se estiverem ausentes ou divergentes. Preencha a última coluna após conferir cada etapa.

| Passo | Ação e contrato local | Feito / divergente (preencher) |
|---:|---|---|
| 1 | Confirmar no painel workspace `<id-sanitizado>`, branch `v1` e grupo `Codeboxd`; salvar backup das definições remotas atuais antes de qualquer publicação. | ☐ Feito / ☐ Divergente |
| 2 | Confirmar que ambos os gates de publicação estão desligados durante a preparação: `CLOUDINARY_POST_IMAGES_CONTRACT_READY=false` e `CLOUDINARY_UPLOADS_ENABLED=false`. | ☐ Feito / ☐ Divergente |
| 3 | Ler `xano/table/post.xs`; conferir campos Cloudinary, `image_asset_record_id`, revisão e índice. Atualizar somente se diferir do contrato local. | ☐ Feito / ☐ Divergente |
| 4 | Aplicar/ler `xano/table/post_image_asset.xs`; confirmar `cleanup_claimed`, campos e índices únicos. | ☐ Feito / ☐ Divergente |
| 5 | Ler `xano/function/PostImages/verify_resource.xs`; conferir a implementação local e a validação de estado/metadados. | ☐ Feito / ☐ Divergente |
| 6 | Ler `xano/function/PostImages/queue_cleanup.xs`; conferir transição, referências e retenção. | ☐ Feito / ☐ Divergente |
| 7 | Ler `xano/function/PostImages/create_post.xs`; conferir sessão, gates e commit do journal/post. | ☐ Feito / ☐ Divergente |
| 8 | Ler `xano/function/PostImages/update_post.xs`; conferir ações de substituir/remover e fila de limpeza. | ☐ Feito / ☐ Divergente |
| 9 | Ler `xano/api/codeboxd/post_image_capabilities_GET.xs`; conferir contrato, limite e gates ainda fechados. | ☐ Feito / ☐ Divergente |
| 10 | Ler `xano/api/codeboxd/post_image_uploads_POST.xs`; conferir reserva e autenticação. | ☐ Feito / ☐ Divergente |
| 11 | Ler `xano/api/codeboxd/post_image_uploads_id_begin_POST.xs`; conferir início/idempotência. | ☐ Feito / ☐ Divergente |
| 12 | Comparar e, se necessário, atualizar `xano/api/codeboxd/post_image_uploads_id_GET.xs`; confirmar os metadados operacionais e que `last_error_code` não é retornado. | ☐ Feito / ☐ Divergente |
| 13 | Ler `xano/api/codeboxd/posts_POST.xs`; confirmar `PostImages/create_post` e compatibilidade com `image_upload`/`storage.create_image`. | ☐ Feito / ☐ Divergente |
| 14 | Ler `xano/api/codeboxd/posts_id_PUT.xs`; confirmar `PostImages/update_post`, ações de imagem e compatibilidade multipart legada. | ☐ Feito / ☐ Divergente |
| 15 | Ler `xano/api/codeboxd/posts_id_DELETE.xs`; confirmar exclusão e tratamento legado do post/journal. | ☐ Feito / ☐ Divergente |
| 16 | Comparar/publicar se necessário `xano/api/codeboxd/admin_post_image_cleanup_candidates_GET.xs`; conferir sessão/admin, retenção vencida e contagem de referências. | ☐ Feito / ☐ Divergente |
| 17 | Publicar e ler `xano/api/codeboxd/admin_post_image_reconciliation_candidates_GET.xs`; conferir estados elegíveis, janela de 24h e zero referências. | ☐ Feito / ☐ Divergente |
| 18 | Atualizar e ler `xano/api/codeboxd/admin_post_image_cleanup_id_claim_POST.xs`; conferir identidade, estado `cleanup_claimed`, aprovação e zero referências. | ☐ Feito / ☐ Divergente |
| 19 | Executar o claim somente com asset descartável e confirmar que a comparação de `updated_at` (ms) com timestamp Xano aceita o valor. Se falhar, parar; **não rodar limpeza real**. | ☐ Feito / ☐ Divergente |
| 20 | Atualizar e ler `xano/api/codeboxd/admin_post_image_cleanup_id_result_POST.xs`; conferir resultados `deleted`, `absent` e `uncertain` vinculados ao claim. | ☐ Feito / ☐ Divergente |
| 21 | Fazer leitura independente dos contratos publicados e confirmar que nenhuma outra rota, schema, função, dado ou ambiente foi incluído. | ☐ Feito / ☐ Divergente |
| 22 | Com os contratos confirmados, ligar `CLOUDINARY_POST_IMAGES_CONTRACT_READY=true`; reler capabilities e confirmar que uploads ainda estão desligados. | ☐ Feito / ☐ Divergente |
| 23 | Preparar o cliente local e reiniciar o Reflex; só então, na janela de teste, ligar `CLOUDINARY_UPLOADS_ENABLED=true` no Xano por último. | ☐ Feito / ☐ Divergente |
| 24 | Executar o smoke test com post e imagem descartáveis; conferir URL `res.cloudinary.com`, imagem no feed e ausência de envio legado `image_upload` ao Xano via log/request history. | ☐ Feito / ☐ Divergente |
| 25 | Ao terminar ou se houver falha, desligar primeiro `CLOUDINARY_UPLOADS_ENABLED` no Xano; depois desligar o gate de contrato se necessário, restaurar a flag local e reiniciar o Reflex. | ☐ Feito / ☐ Divergente |
