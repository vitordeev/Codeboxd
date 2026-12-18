# Publicação no Xano e teste de API — 18/12/2026

- Suíte completa com serviços reais desligados: 960 testes OK (27 novos em `tests/test_message_photos.py`).
- Backup do workspace antes da prévia e da aplicação, fora do repositório. Prévia: 3 campos novos em `private_message` (`image_url`, `image_width`, `image_height`; `body` passa a opcional) e 3 rotas atualizadas (envio, histórico, denúncia). Aplicação aprovada pelo usuário; 0 outros documentos alterados; diferenças restantes só de exportação (padrões `= 0` omitidos e ordem de `output`).
- API com a conta do usuário, sem gravar nada: histórico devolve os campos de imagem; envio vazio → 400; envio com URL Cloudinary de outro dono → 400; histórico continua com o mesmo número de mensagens.
- Pendente: envio real de foto pelo navegador com duas contas (2.2).
