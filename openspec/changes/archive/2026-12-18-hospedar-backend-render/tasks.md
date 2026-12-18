## 1. Configuração

- [x] 1.1 Criar `render.yaml` com web service Python do backend Reflex, health check `/ping`, variáveis sem valores e `REFLEX_SECRET_KEY` gerado. 18/12/2026: `render.yaml` criado; 19 variáveis declaradas, segredos com `sync: false`.
- [x] 1.2 Validar localmente o comando de início em modo backend-only a partir de estado limpo e cobrir o Blueprint com teste unitário. 18/12/2026: sem `.web`, `reflex run --env prod --backend-only` subiu em ~3 s, criou só `.web/backend`, `/ping` e `/_health` 200; `tests/test_render_blueprint.py` 3 OK (comando, segredos sem valor, todas as variáveis do `.env.example`).
- [x] 1.3 Documentar em `docs/DEPLOY_RENDER.md` a ordem Render → Netlify → `REFLEX_DEPLOY_URL` e as variáveis a preencher. 18/12/2026: `docs/DEPLOY_RENDER.md` criado e referenciado em `DEPLOY_NETLIFY.md`.

## 2. Publicação

- [x] 2.1 Com o serviço criado pelo usuário no Render, confirmar `/ping` 200 na URL pública e registrar a URL do backend para `preparar-deploy-netlify` 3.2. 18/12/2026: `https://codeboxd-backend.onrender.com/ping` 200 `"pong"`; WebSocket aceito só da origem Netlify. [Evidência](validation/publicacao-render-2026-12-18.md).
