## Decisions

- **Páginas estáticas em Reflex** (`pages/legal.py`), sem estado, com `LEGAL_VERSION = "2026-12-18"` exportada para o aceite do cadastro (change `proteger-cadastro-login-cors`).
- **Headers** em `[[headers]] for = "/*"`. A CSP fica em `Content-Security-Policy-Report-Only`, para não quebrar o websocket do Reflex, o Cloudinary ou as capas do TMDB no lançamento. A política aplicada vem depois da entrega.
- **`Permissions-Policy: camera=(self)`**, porque o anexo de fotos usa câmera via `capture`.
- **Documentação** centralizada em `docs/SEGURANCA.md` e referenciada na change. Nenhum segredo nem valor de `.env` vai para o documento.
