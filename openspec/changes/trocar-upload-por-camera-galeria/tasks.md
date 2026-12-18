## 1. Implementação (após `enviar-fotos-mensagens` criar `image_picker`)

- [x] 1.1 Trocar as áreas de upload do post, foto de perfil e banner (`pages/social.py`) pelo `image_picker`.
  - 18/12/2026: banner (`profile_banner_upload`) e foto (`profile_avatar_upload`) usam `image_picker(..., label=..., show_selected=True)` sem handler: a seleção fica no upload e continua preparada pelos botões "Preparar banner"/"Preparar foto" (`rx.upload_files`). O post (`post_image_upload`) usa `image_picker('post_image_upload', S.stage_post_image)` e segue preparando ao escolher; "Descartar seleção" e remover/manter ficaram iguais. `image_picker` ganhou `on_select` opcional, `label`, `show_selected` ("Arquivo escolhido: ..."), `accept` e `max_size` (padrões iguais aos de antes: PNG/JPG/WEBP/GIF, 5 MB); a variante compacta das mensagens não mudou.
- [x] 1.2 Trocar as áreas de capa manual no cadastro e na edição de obra (`pages/admin.py`) pelo `image_picker`.
  - 18/12/2026: `catalog_cover_create_upload` e `catalog_cover_edit_upload` usam `image_picker` sem handler, com rótulo e nome do arquivo; "Preparar capa" (`stage_catalog_cover(rx.upload_files(...), mode)`) e "Remover seleção" sem mudança. Arrastar e soltar deixou de existir. CSS: bloco curto no fim de `assets/codeboxd.css` (`.image-picker-field`, `-label`, `-selected`).
- [x] 1.3 Testes: nenhuma área de arrastar restante nas páginas; preparação de cada tela continua funcionando; suíte completa.
  - 18/12/2026: novo `tests/test_camera_gallery_pickers.py` (sem `rx.upload(` nem textos de arrastar/"Selecionar capa" em `social.py`/`admin.py`; cada tela com `image_picker` e o `upload_id` original; botões de preparação com os mesmos ids; renderização de perfil, post e admin com câmera/galeria; sem handler o upload só guarda a seleção). `tests/test_feed_list_workflows.py` ajustado ao novo nível do dropzone dentro do seletor. Suíte com flags Cloudinary desligadas e URLs/tokens vazios: `Ran 988 tests ... OK`. `reflex compile`: "App compiled successfully" (`reflex.lock` restaurado). Nada publicado no Xano; nenhum serviço real chamado. Navegador fica para 2.1.

## 2. Aceite

- [ ] 2.1 Navegador em 1440px e 390px: botões visíveis nas cinco telas; escolher imagem pela galeria e confirmar a preparação; registrar que a câmera só abre em aparelho móvel real.
