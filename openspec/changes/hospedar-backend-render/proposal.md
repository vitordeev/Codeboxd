## Why

O frontend vai para a Netlify, mas o backend Python do Reflex precisa de um serviço público com WebSocket. Em 18/12/2026 o usuário escolheu o Render para o backend. Sem essa URL, `preparar-deploy-netlify` 3.2 não pode ser concluída.

## What Changes

- Adicionar `render.yaml` (Blueprint) com um web service Python nativo (sem Docker) que roda só o backend: `reflex run --env prod --backend-only --backend-host 0.0.0.0 --backend-port $PORT`, health check em `/ping`.
- Declarar as variáveis do backend sem valores (`sync: false`) e gerar `REFLEX_SECRET_KEY` no Render, para as sessões sobreviverem a novos deploys.
- Documentar em `docs/DEPLOY_RENDER.md` a ordem: Render → URL do backend → Netlify com `REFLEX_API_URL` → `REFLEX_DEPLOY_URL` no Render.

## Capabilities

### New Capabilities

### Modified Capabilities

## Impact

Configuração de deploy e documentação. Sem mudança de código do app, Xano ou Cloudinary. A criação do serviço na conta Render e o cadastro dos valores secretos são feitos pelo usuário no painel.
