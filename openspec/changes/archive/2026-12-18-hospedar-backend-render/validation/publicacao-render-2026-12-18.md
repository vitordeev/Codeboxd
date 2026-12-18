# Publicação no Render — 18/12/2026

- O usuário criou o serviço `codeboxd-backend` pelo Blueprint (`render.yaml`), branch `main`, e preencheu as variáveis no painel do Render. Nenhum valor secreto passou pela conversa ou pelo repositório.
- Variáveis sem valor no `.env` local: `CLOUDINARY_POST_IMAGES_CONTRACT_READY`, `LIBRARY_PAGINATION_ENABLED` e `DEFAULT_LIST_IDENTITY_ENABLED` foram preenchidas com `false`, igual ao comportamento local (o padrão no código é `false`).
- URL pública do backend: `https://codeboxd-backend.onrender.com`.
- `GET /ping`: HTTP 200, corpo `"pong"`, em cerca de 1,1 s (conferido daqui com curl).
- `REFLEX_DEPLOY_URL` criada depois, com a URL do Netlify. Handshake WebSocket em `/_event`: `101` com `Origin: https://codeboxds.netlify.app` e `403` com uma origem estranha (CORS restrito de `proteger-cadastro-login-cors` funcionando em produção).
