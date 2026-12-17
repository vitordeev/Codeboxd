## Implementação local

- [x] 1. Confirmar `.env` ignorado, nomes de variáveis Cloudinary esperados e ausência de segredos em código, logs, docs e artefatos versionáveis.
- [x] 2. Implementar upload autenticado de foto de perfil para Cloudinary; manter URL antiga se upload ou atualização do perfil falhar.
- [x] 3. Implementar upload de capa para cadastro/edição manual no admin; preservar capas externas de provedores e não usar armazenamento de imagem do Xano como fallback.
- [x] 4. Adicionar fallback para avatar/capas ausentes ou com falha de carregamento nos caminhos públicos e administrativos relevantes.
- [x] 5. Cobrir validações, erros, limites, ausência de credenciais e persistência da URL com testes locais simulados.
- [x] 6. Executar testes pertinentes, `pip check` e `reflex compile --dry`; registrar resultados e limitações.
- [x] 7. Preparar o plano e os contratos locais Xano para `PUT /profile`, `POST /admin/catalog` e `PUT /admin/catalog/{id}`; publicar somente os alvos explicitamente aprovados.

## Validação externa

- [x] 8. Após aprovação do plano de publicação, confirmar por leitura independente os três contratos publicados em workspace <id-sanitizado>/branch `v1`/grupo Codeboxd; não alterar dados.
- [x] 9. Validar no navegador, com conta admin, upload e exibição de imagens descartáveis em perfil e obra manual, fallback, recarga e preservação de imagens de provedores. Requer execução manual pelo usuário; nenhuma ferramenta de navegador está conectada nesta sessão.
- [x] 10. Registrar separadamente validação local, Xano e navegador; manter aberta qualquer verificação não realizada.

## Fora desta etapa / adiado

- [x] 11. Não migrar URLs/imagens existentes; plano para uma futura migração aprovada está registrado em `design.md`.

## Evidências da sessão — 2026-11-29

- **Implementação local:** upload server-side usa `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY` e `CLOUDINARY_API_SECRET`; credenciais não são retornadas ao cliente. Os recursos têm namespaces próprios por usuário/admin e limite de 5 MiB. Perfil persiste o `secure_url`; capa manual usa o URL do Cloudinary; a capa anterior é mantida quando não há nova seleção ou a atualização falha. Capas de TMDB, Jikan, Kitsu e Open Library permanecem externas. Fallback de falha foi ligado aos avatares e às capas públicas/administrativas.
- **Configuração:** `.env` está ignorado pelo Git e contém as três credenciais (valores não registrados). Por autorização específica do usuário, `CLOUDINARY_PROFILE_IMAGES_ENABLED=true` e `CLOUDINARY_MANUAL_COVERS_ENABLED=true` foram ativadas somente no `.env` local. `CLOUDINARY_UPLOADS_ENABLED=false` e `CLOUDINARY_POST_IMAGES_CONTRACT_READY=false` continuam desligadas; o exemplo mantém os três fluxos com defaults false.
- **Segredos:** varredura dos valores Cloudinary do `.env` contra fontes e documentação rastreadas/não rastreadas, excluindo `.env`, não encontrou correspondências.
- **Testes locais:** `.venv` — 131 testes direcionados passaram (`test_cloudinary_uploads`, `test_cloudinary_profile_catalog`, `test_post_image_flow`, `test_admin`, `test_social`, `test_feed_list_workflows`) e mais 8 testes de contrato do catálogo manual passaram; `pip check` sem dependências quebradas; `reflex compile --dry` passou; `git diff --check` passou. Os testes de integração usam respostas e transporte simulados.
- **Contratos Xano locais:** `xano/api/codeboxd/profile_PUT.xs`, `xano/api/codeboxd/admin_catalog_POST.xs` e `xano/api/codeboxd/admin_catalog_id_PUT.xs`. Os campos existentes `avatar_url`/`cover_url` sao preservados; validacoes exigem URL HTTPS canonica do Cloudinary e namespace correspondente em novos uploads. URLs antigas inalteradas e fontes externas sao preservadas.
- **Xano remoto — publicação autorizada em 2026-11-29:** destino confirmado por leitura de metadados: workspace `<id-sanitizado>`, branch `v1` live, grupo `Codeboxd`. O app usa a mesma instância e não envia seletor de branch. Antes da primeira publicação, os três contratos remotos foram copiados para `.local/cloudinary-xano-rollback-2026-11-29/` (`profile.xs`, `admin_catalog.xs`, `admin_catalog_id.xs`) com manifesto; o diretório está ignorado pelo Git. `PUT /profile` e `POST /admin/catalog` foram publicados isoladamente e lidos de volta; comparações semânticas com os arquivos locais passaram. Em 29/11, o dry-run apontou somente `query admin/catalog/{id} PUT` / `update`, sem avisos, registros ou variáveis. O endpoint foi publicado isoladamente; leitura independente confirmou correspondência semântica com `admin_catalog_id_PUT.xs`. A mesma leitura confirmou `PUT /profile` e `POST /admin/catalog` inalterados e correspondentes aos arquivos locais. Recibos sanitizados em `.local/cloudinary-xano-rollback-2026-11-29/admin_catalog_id_preflight.json`, `admin_catalog_id-publication.json` e `admin_catalog_id-publication-readback.xs`. Nenhum schema, dado, variável de ambiente ou outro endpoint foi publicado. Tarefa 8 concluída; tarefa 9 de navegador continua aberta.
- **Cloudinary:** com autorização específica, enviei dois PNGs sintéticos 1×1 pelos adaptadores de perfil/capa, em namespaces de teste `u999999`. Ambos retornaram URL canônica `res.cloudinary.com`; cada asset temporário foi destruído pelo `public_id` exato e o Cloudinary confirmou `result=ok`/HTTP 200. Não houve gravação no Xano e nenhum asset de teste permaneceu. Isso valida configuração/transporte Cloudinary, não a associação com a conta admin nem o fluxo completo do app.
- **Navegador:** não validado; nenhuma ferramenta de navegador está conectada nesta sessão. A validação manual continua necessária.
- **Migração:** nenhuma URL ou arquivo existente foi alterado. A proposta de inventário, backup, cópia, verificação e rollback está em `design.md`; a migração exige aprovação específica.
- **Mapa das imagens:** `profile.avatar_url` vem do Xano; agora uploads novos passam pelo Cloudinary quando a flag dedicada está ativa, enquanto URLs antigas continuam legíveis. `profile.banner_url` também vem do Xano, mas o arquivo atual é salvo no diretório de uploads do Reflex (`upload_profile_banner`) e não é Cloudinary; banner está fora do escopo desta change. `media.cover_url` é o campo Xano das capas: TMDB/Jikan/Kitsu/Open Library continuam fornecendo suas URLs originais; para cadastro manual, o novo seletor envia imagem ao Cloudinary. `posts.image`/`image_url` percorre o fluxo da change original de posts: quando a integração está ativa usa reserva/Cloudinary; com `CLOUDINARY_UPLOADS_ENABLED=false`, o código atual ainda chama o multipart legado `/posts` com `image_upload` e `storage.create_image` no Xano. Essa rota ainda pode receber processamento/marca d'água e precisa da conclusão/ativação da change original. Mascotes/logos usados no login e descoberta são arquivos estáticos locais, não Xano. Não foram localizados outros uploads de imagem no app.
- **Adiamentos:** deploy no Netlify e homologação Xano isolada continuam fora desta etapa, conforme decisão do usuário.

### Roteiro manual de navegador pendente

1. Reinicie o processo Reflex local para carregar as flags locais já habilitadas e entre com a conta admin. `PUT /profile` e `POST /admin/catalog` já foram publicados e lidos de volta na branch `v1`; `PUT /admin/catalog/{id}` ainda está pendente antes do roteiro completo de navegador.
2. Em Perfil → Editar perfil, escolha PNG/JPG/WebP/GIF de teste (até 5 MB), prepare e salve. Esperado: `PUT /profile` envia `avatar_url` em `https://res.cloudinary.com/<conta-sanitizada>/codeboxd/avatars/u{admin_id}/...`; o perfil mostra a imagem após salvar e após recarga. Guarde uma cópia local da foto atual para poder restaurar a imagem visual depois do teste.
3. No Admin → categoria → Adicionar obra → Cadastro manual, crie uma obra claramente marcada como descartável, selecione/prepare uma capa de teste e cadastre. Esperado: `POST /admin/catalog` envia `cover_url` Cloudinary no namespace `manual-covers/u{admin_id}`, a capa aparece e permanece após recarga.
4. Crie outra obra descartável sem capa. Esperado: o card mostra o placeholder. Para simular URL quebrada sem editar dados reais, use DevTools → Network request blocking para bloquear `res.cloudinary.com`, recarregue uma página com avatar/capa já carregados e confirme o fallback; desbloqueie em seguida.
5. Na obra manual descartável, substitua a capa por outra imagem e salve. Esperado: novo `public_id`/URL Cloudinary, exibição da nova imagem após recarga e URL anterior ainda acessível até política de limpeza aprovada.
6. Abra obras com capas existentes do TMDB, Kitsu e Open Library, além de uma capa legada conhecida. Esperado: capas dos provedores e URLs legadas continuam sendo exibidas sem regravação.
7. Confira Network: apenas os três endpoints de perfil/catálogo do plano, respostas sem credenciais, URL Cloudinary em `avatar_url`/`cover_url`, nenhuma imagem enviada como multipart para Xano. Exclua somente as obras descartáveis criadas para o teste, se o endpoint permitir; não remova referências de usuários reais.

O teste visual da foto altera o URL do perfil admin. Restaure a foto visual usando o arquivo original salvo localmente após capturar a evidência. A validação de banner permanece fora do escopo.

### Retorno de navegador do usuário - 2026-11-30

- O teste relatado nesta rodada foi de criação de posts e não validou avatar, capa manual, fallback ou capas de provedores.
- Não há nova evidência de navegador para perfil ou catálogo nesta rodada. A tarefa 9 permanece aberta; os ensaios Cloudinary sintéticos anteriores não substituem a validação ponta a ponta no navegador/admin.
- Nenhuma tarefa foi marcada concluída com base no teste de posts.

### Resultados de navegador informados pelo usuário - 2026-11-30

- **PASSOU — foto de perfil:** atualização concluída e o avatar apareceu no card do post após recarregar. O host da URL não foi conferido; não registrar `res.cloudinary.com` como verificado.
- **PASSOU — obra manual com capa:** criação e substituição da capa funcionaram. O host da URL não foi informado nesta validação.
- **PASSOU — obra manual sem capa:** o fallback padrão apareceu.
- **PASSOU — imagens de provedores e antigas:** continuaram sendo exibidas normalmente.
- **PASSOU — limpeza das obras de teste:** o usuário confirmou que as obras descartáveis foram excluídas pelo app.
- **Ainda não confirmado:** o teste separado de fallback quando uma URL de imagem existente falha ao carregar; também não foi informado se as flags locais foram restauradas. A tarefa 9 continua aberta até confirmar o cenário de URL quebrada.
- **Aceite de arquivamento:** o usuário autorizou arquivar esta change mesmo sem verificar o fallback de URL quebrada no navegador e sem consultar as flags locais. Esses pontos continuam explicitamente não verificados; este aceite não os converte em evidência de teste.
- **Limite da evidência:** os itens acima são resultados de navegador informados pelo usuário. A exclusão das obras não comprova, por si só, a remoção dos assets correspondentes no Cloudinary.

### Retificação dos detalhes de URL - 2026-11-30

- O usuário esclareceu que não conferiu se a URL do avatar começa com `res.cloudinary.com`. A URL Cloudinary da capa manual também não foi descrita neste relato. Persistência e exibição foram aprovadas, mas os hosts não ficam confirmados por esta evidência.
- O banner continua quebrado e está fora desta change. O fallback para URL existente quebrada e os valores atuais das flags locais não foram testados/verificados.

### Diagnostico de capa manual relatado pelo usuario - 2026-12-08

- O usuario conseguiu cadastrar uma obra manual, mas informou que a imagem nao foi enviada.
- Inspecao local encontrou `CLOUDINARY_MANUAL_COVERS_ENABLED` ausente no `.env`. O adaptador usa essa flag dedicada e rejeita o upload quando ela nao esta explicitamente em `true`; `CLOUDINARY_UPLOADS_ENABLED` controla o fluxo diferente de imagens de publicacoes.
- A flag local de capas manuais foi restaurada como `true`, conforme autorizacao anterior registrada nesta change. As credenciais estao configuradas, mas seus valores nao foram lidos nem registrados.
- O formulario exige selecionar o arquivo, clicar em **Preparar capa** e depois em **Validar e cadastrar**. O processo Reflex precisa ser reiniciado para carregar a configuracao atualizada.
- A tentativa relatada ocorreu antes desta correcao local. O envio Cloudinary, a persistencia da URL e a exibicao apos reinicio ainda aguardam nova validacao do usuario; a tarefa 9 permanece aberta.

### Retorno sobre exibicao no feed - 2026-12-08

- Apos a flag local ser corrigida, o usuario confirmou que selecionar a imagem e clicar em **Preparar capa** fez o envio funcionar.
- O usuario relatou que a imagem nao apareceu ao voltar ao feed. O cadastro de uma obra no catalogo nao cria automaticamente uma publicacao: o feed mostra publicacoes, e a capa aparece nelas quando uma obra e associada ao post.
- Ainda nao foi confirmado se uma publicacao foi criada e se a obra manual foi selecionada no campo de associacao. Nenhum defeito no render do feed pode ser concluido sem essa informacao; manter o aceite integrado aberto.

### Aceite em navegador com contas reais — 17/12/2026

- Ambiente: app local em produção na porta 3030, sobre `origin/main` `04c5595`. Na cópia do `.env` da worktree de aceite foram ligados `CLOUDINARY_PROFILE_IMAGES_ENABLED=true` e `CLOUDINARY_MANUAL_COVERS_ENABLED=true`; o `.env` principal não foi alterado. Os logins do usuário e do admin foram feitos pelo usuário num Chrome controlado por Playwright.
- Perfil: em "Editar perfil", com um PNG descartável de 400×400, "Preparar foto" mostrou "Foto selecionada. Ela será enviada ao Cloudinary ao salvar o perfil." e "Salvar perfil" mostrou "Perfil atualizado.". O avatar passou a vir de `res.cloudinary.com` (400px) e continuou após recarregar. Depois, o avatar original foi restaurado por `PUT /profile` a partir de um snapshot do `GET /profiles/{id}`; os cinco campos conferem e o navegador voltou a mostrar a imagem original (447px).
- Obra manual 279: em "Editar", com um PNG descartável de 400×600, "Preparar capa" e depois "Salvar alterações" mostraram "Obra atualizada.". A ficha `/obra/279` mostrou a capa de `res.cloudinary.com` (400×600) em 1440px e 390px. Antes da capa, a mesma ficha mostrava o placeholder (fallback).
- Imagens de provedores preservadas: a listagem do admin, após rolar a página, mostrou 29 capas de `image.tmdb.org` e 3 do Cloudinary, sem nenhuma imagem quebrada.
- Ficaram no Cloudinary os dois assets de teste e o avatar de teste que deixou de ser usado; a obra 279 segue com a capa de teste. Para publicar, os dois flags precisam estar ligados no ambiente de produção.
