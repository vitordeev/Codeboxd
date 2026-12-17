## 1. Aplicação

- [x] 1.1 Enviar o banner ao Cloudinary com o adaptador de imagens de perfil, sem gravar em disco; cobrir tipos, tamanho, flag desligado e falha do provedor com testes.
- [x] 1.2 Adicionar a remoção do banner no editor de perfil e o estado de pré-visualização, seguindo o fluxo do avatar; testes de estado.
- [x] 1.3 Manter `profile_banner_src` para URLs locais legadas apenas na exibição; testes existentes passando.

## 2. Xano

- [x] 2.1 Atualizar os contratos no repositório (`profile.xs`, `profile_PUT.xs` e o GET de perfis) de forma aditiva; validar sintaxe e testes de contrato.
- [x] 2.2 Fazer backup e prévia limitada à coluna e aos dois endpoints; obter aprovação específica do usuário. 17/12/2026: exportação completa salva fora do repositório (`Codeboxd-backups/xano-banner-20261217/antes-preview.xs`); prévia `multidoc/dry-run` (`partial=true`, `delete=false`) limitada a 3 operações: tabela `profile` atualizada, campo `banner_url` adicionado e `profile PUT` com `code` e `error` alterados; nada apagado ou truncado. Publicação aprovada pelo usuário em 17/12/2026 ("faça então").
- [x] 2.3 Publicar e confirmar por leitura independente a coluna `banner_url`, a gravação no `PUT` e a devolução no `GET`. 17/12/2026 (parcial): `multidoc` aplicado (HTTP 200) com o remoto idêntico ao da prévia; nova exportação independente confirmou os 2 documentos iguais aos do repositório e 0 outros documentos alterados; `GET /profiles/{id}` da conta usada no aceite devolve `banner_url` (vazio). Falta confirmar a gravação pelo `PUT` com URL Cloudinary real, que será feita no aceite 3.2. Gravação pelo `PUT` confirmada no aceite 3.2: o `GET` devolveu a URL Cloudinary em `codeboxd/banners/u<id>/` e, após a remoção, vazio.

## 3. Validação

- [x] 3.1 Rodar a suíte local, `reflex compile --dry`, `git diff --check` e `openspec validate`. 17/12/2026: `python -m unittest discover -s tests` rodou 835 testes; 6 falhas, todas pré-existentes em `origin/main` (5 em `test_discovery`, 1 em `test_home_background`, em correção na change `incluir-obras-manuais-na-busca`); nenhuma falha nova. `reflex compile --dry`, `git diff --check` e `openspec validate` registrados acima.
- [x] 3.2 Aceitar em navegador, com Xano real: enviar, recarregar, ver como visitante, remover e restaurar o estado original da conta usada. 17/12/2026, app desta branch em modo produção local com `CLOUDINARY_PROFILE_IMAGES_ENABLED=true` e Xano real, Chrome via Playwright: snapshot do perfil antes; PNG 1500×500 preparado ("Banner selecionado…"), "Perfil atualizado." ao salvar, imagem carregada de `res.cloudinary.com` (`/codeboxd/banners/`, 1500 px) antes e depois da recarga; visitante anônimo em `/perfil/<id>` vê o mesmo banner; "Remover banner atual" + salvar retirou o banner, também após recarga; sem overflow horizontal em 1440 e 390 px. Estado final do perfil igual ao snapshot nos 5 campos (banner vazio, avatar preservado). Limitação: o arquivo enviado permanece no Cloudinary sem referência, como já ocorre com avatares substituídos; não há limpeza automática de imagens de perfil nesta change. Capturas com dados reais ficaram fora do repositório.

## Evidências — implementação local (17/12/2026)

Worktree `.local/worktrees/banner-cloudinary-20261217`, branch `feat/banner-cloudinary-20261217` (base `origin/main` `04c5595`). Somente implementação local e testes simulados: nenhuma chamada real ao Cloudinary ou ao Xano e nenhuma publicação.

- 1.1 `services/cloudinary_uploads.py`: nova `upload_profile_banner_image`, que reaproveita `_upload_managed_image` com o flag `CLOUDINARY_PROFILE_IMAGES_ENABLED` (exatamente `true`) e o `public_id` `codeboxd/banners/u{id}/{uuid}`; o namespace `banners` foi incluído na validação de identidade. O antigo `upload_profile_banner`, que gravava em `_upload/profiles/{id}`, foi substituído por `stage_profile_banner`, que guarda os bytes só em variável privada do backend; o envio ao Cloudinary ocorre em `save_profile`. Testes: tipos PNG/JPG/WEBP/GIF, limite de 5 MB, SVG/assinatura inválida, flag ausente/`false`/`1`/`yes` sem rede, falha do provedor sanitizada e sem nova tentativa, recibo de outro namespace rejeitado e diretório de uploads vazio após o preparo.
- 1.2 Editor de perfil (`pages/social.py`): "Preparar banner", nome do arquivo selecionado, "Remover seleção" e "Remover/Manter banner atual", no mesmo padrão do avatar. Estado: `profile_banner_filename`, `profile_banner_mime`, `profile_banner_remove_requested`, `remove_staged_profile_banner` e `request_profile_banner_removal`. A remoção envia `banner_url` vazio no `PUT /profile`. Falha no `PUT` preserva o banner anterior e reaproveita a URL já enviada na nova tentativa; troca de sessão durante o envio não salva. Pré-visualização: nome do arquivo, como no avatar (sem imagem em memória no navegador).
- 1.3 `profile_banner_src` mantido sem mudança de comportamento, só com docstring de leitura legada; `test_banner_display_recovers_existing_file_from_previous_local_port` segue passando.
- 2.1 `xano/table/profile.xs` e o `input`/`data` de `profile_PUT.xs` já tinham `banner_url`; `profiles_user_id_GET.xs` devolve a linha completa do perfil (sem `output`), logo já inclui o campo. Mudança feita: o `api.lambda` de `profile_PUT.xs` passou a validar também `banner_url` (vazio, igual ao atual, ou URL Cloudinary `codeboxd/banners/u{auth.id}/...`), espelhando o avatar; banners locais legados continuam aceitos quando não mudam. `profiles_GET.xs` (busca da comunidade) não foi alterado porque a listagem não exibe banner. Contrato verificado por `tests/test_profile_banner.py` (`ProfileBannerContractTests`), inclusive avaliando o lambda no Node com 9 casos.

Comandos (worktree):

- `.venv/Scripts/python.exe -m unittest tests.test_profile_banner tests.test_profile_upload tests.test_cloudinary_uploads tests.test_cloudinary_profile_catalog`: 42 testes, OK.
- `reflex compile --dry`: "App compiled successfully"; `reflex.lock/package.json` restaurado com `git restore reflex.lock` em seguida.
- `git diff --check`: sem apontamentos.
- `openspec validate persistir-banner-perfil-cloudinary --type change`: válido.

Pendências: 2.2 e 2.3 (backup, prévia, aprovação e publicação no Xano, incluindo o novo lambda do `PUT`), 3.1 (suíte completa, a cargo do orquestrador) e 3.2 (aceite em navegador).
