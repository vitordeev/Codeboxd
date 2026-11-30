## Implementação local

- [x] 1. Confirmar `.env` ignorado, nomes de variáveis Cloudinary esperados e ausência de segredos em código, logs, docs e artefatos versionáveis.
- [x] 2. Implementar upload autenticado de foto de perfil para Cloudinary; manter URL antiga se upload ou atualização do perfil falhar.
- [x] 3. Implementar upload de capa para cadastro/edição manual no admin; preservar capas externas de provedores e não usar armazenamento de imagem do Xano como fallback.
- [x] 4. Adicionar fallback para avatar/capas ausentes ou com falha de carregamento nos caminhos públicos e administrativos relevantes.
- [x] 5. Cobrir validações, erros, limites, ausência de credenciais e persistência da URL com testes locais simulados.
- [x] 6. Executar testes pertinentes, `pip check` e `reflex compile --dry`; registrar resultados e limitações.
- [x] 7. Preparar plano/rascunho dos contratos locais Xano para `PUT /profile`, `POST /admin/catalog` e `PUT /admin/catalog/{id}` se necessário; sem publicar até autorização específica.

## Validação externa

- [ ] 8. Após aprovação do plano de publicação, confirmar por leitura independente os três contratos publicados em workspace 147717/branch `v1`/grupo Codeboxd; não alterar dados.
- [ ] 9. Validar no navegador, com conta admin, upload e exibição de imagens descartáveis em perfil e obra manual, fallback, recarga e preservação de imagens de provedores. A validação depende de sessão de navegador acessível e do trecho final do pedido, que chegou truncado.
- [x] 10. Registrar separadamente validação local, Xano e navegador; manter aberta qualquer verificação não realizada.

## Fora desta etapa / adiado

- [x] 11. Não migrar URLs/imagens existentes; plano para uma futura migração aprovada está registrado em `design.md`.

## Evidências da sessão — 2026-11-29

- **Implementação local:** upload server-side usa `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY` e `CLOUDINARY_API_SECRET`; credenciais não são retornadas ao cliente. Os recursos têm namespaces próprios por usuário/admin e limite de 5 MiB. Perfil persiste o `secure_url`; capa manual usa o URL do Cloudinary; a capa anterior é mantida quando não há nova seleção ou a atualização falha. Capas de TMDB, Jikan, Kitsu e Open Library permanecem externas. Fallback de falha foi ligado aos avatares e às capas públicas/administrativas.
- **Configuração:** `.env` está ignorado pelo Git e contém as três credenciais (valores não registrados). Por autorização específica do usuário, `CLOUDINARY_PROFILE_IMAGES_ENABLED=true` e `CLOUDINARY_MANUAL_COVERS_ENABLED=true` foram ativadas somente no `.env` local. `CLOUDINARY_UPLOADS_ENABLED=false` e `CLOUDINARY_POST_IMAGES_CONTRACT_READY=false` continuam desligadas; o exemplo mantém os três fluxos com defaults false.
- **Segredos:** varredura dos valores Cloudinary do `.env` contra fontes e documentação rastreadas/não rastreadas, excluindo `.env`, não encontrou correspondências.
- **Testes locais:** `.venv` — 131 testes direcionados passaram (`test_cloudinary_uploads`, `test_cloudinary_profile_catalog`, `test_post_image_flow`, `test_admin`, `test_social`, `test_feed_list_workflows`) e mais 8 testes de contrato do catálogo manual passaram; `pip check` sem dependências quebradas; `reflex compile --dry` passou; `git diff --check` passou. Os testes de integração usam respostas e transporte simulados.
- **Contratos Xano locais preparados, não publicados:** `xano/api/codeboxd/profile_PUT.xs`, `xano/api/codeboxd/admin_catalog_POST.xs` e `xano/api/codeboxd/admin_catalog_id_PUT.xs`. Os campos existentes `avatar_url`/`cover_url` são preservados; validações propostas exigem URL HTTPS canônica do Cloudinary e namespace correspondente em novos uploads. URLs antigas inalteradas e fontes externas são preservadas.
- **Xano remoto:** uma leitura de metadados confirmou workspace `147717`, branch `v1` como live, única branch retornada. `XANO_SOCIAL_URL` usa a mesma instância e o grupo Codeboxd; o app não envia seletor de branch. Isso confirma o destino, mas não os três contratos de perfil/catálogo publicados. Nenhuma mutação/publicação nem leitura autenticada desses endpoints foi executada.
- **Cloudinary:** com autorização específica, enviei dois PNGs sintéticos 1×1 pelos adaptadores de perfil/capa, em namespaces de teste `u999999`. Ambos retornaram URL canônica `res.cloudinary.com`; cada asset temporário foi destruído pelo `public_id` exato e o Cloudinary confirmou `result=ok`/HTTP 200. Não houve gravação no Xano e nenhum asset de teste permaneceu. Isso valida configuração/transporte Cloudinary, não a associação com a conta admin nem o fluxo completo do app.
- **Navegador:** não validado; nenhuma ferramenta de navegador está conectada nesta sessão. O prompt atual completou os passos esperados, mas a validação manual continua necessária.
- **Migração:** nenhuma URL ou arquivo existente foi alterado. A proposta de inventário, backup, cópia, verificação e rollback está em `design.md`; a migração exige aprovação específica.
- **Mapa das imagens:** `profile.avatar_url` vem do Xano; agora uploads novos passam pelo Cloudinary quando a flag dedicada está ativa, enquanto URLs antigas continuam legíveis. `profile.banner_url` também vem do Xano, mas o arquivo atual é salvo no diretório de uploads do Reflex (`upload_profile_banner`) e não é Cloudinary; banner está fora do escopo desta change. `media.cover_url` é o campo Xano das capas: TMDB/Jikan/Kitsu/Open Library continuam fornecendo suas URLs originais; para cadastro manual, o novo seletor envia imagem ao Cloudinary. `posts.image`/`image_url` percorre o fluxo da change original de posts: quando a integração está ativa usa reserva/Cloudinary; com `CLOUDINARY_UPLOADS_ENABLED=false`, o código atual ainda chama o multipart legado `/posts` com `image_upload` e `storage.create_image` no Xano. Essa rota ainda pode receber processamento/marca d'água e precisa da conclusão/ativação da change original. Mascotes/logos usados no login e descoberta são arquivos estáticos locais, não Xano. Não foram localizados outros uploads de imagem no app.
- **Adiamentos:** deploy no Netlify e homologação Xano isolada continuam fora desta etapa, conforme decisão do usuário.

### Roteiro manual de navegador pendente

1. Reinicie o processo Reflex local para carregar as flags locais já habilitadas e entre com a conta admin. O Xano precisa primeiro receber os contratos aprovados; nenhum deles foi publicado nesta rodada.
2. Em Perfil → Editar perfil, escolha PNG/JPG/WebP/GIF de teste (até 5 MB), prepare e salve. Esperado: `PUT /profile` envia `avatar_url` em `https://res.cloudinary.com/.../codeboxd/avatars/u{admin_id}/...`; o perfil mostra a imagem após salvar e após recarga. Guarde uma cópia local da foto atual para poder restaurar a imagem visual depois do teste.
3. No Admin → categoria → Adicionar obra → Cadastro manual, crie uma obra claramente marcada como descartável, selecione/prepare uma capa de teste e cadastre. Esperado: `POST /admin/catalog` envia `cover_url` Cloudinary no namespace `manual-covers/u{admin_id}`, a capa aparece e permanece após recarga.
4. Crie outra obra descartável sem capa. Esperado: o card mostra o placeholder. Para simular URL quebrada sem editar dados reais, use DevTools → Network request blocking para bloquear `res.cloudinary.com`, recarregue uma página com avatar/capa já carregados e confirme o fallback; desbloqueie em seguida.
5. Na obra manual descartável, substitua a capa por outra imagem e salve. Esperado: novo `public_id`/URL Cloudinary, exibição da nova imagem após recarga e URL anterior ainda acessível até política de limpeza aprovada.
6. Abra obras com capas existentes do TMDB, Kitsu e Open Library, além de uma capa legada conhecida. Esperado: capas dos provedores e URLs legadas continuam sendo exibidas sem regravação.
7. Confira Network: apenas os três endpoints de perfil/catálogo do plano, respostas sem credenciais, URL Cloudinary em `avatar_url`/`cover_url`, nenhuma imagem enviada como multipart para Xano. Exclua somente as obras descartáveis criadas para o teste, se o endpoint permitir; não remova referências de usuários reais.

O teste visual da foto altera o URL do perfil admin. Restaure a foto visual usando o arquivo original salvo localmente após capturar a evidência. A validação de banner permanece fora do escopo.
