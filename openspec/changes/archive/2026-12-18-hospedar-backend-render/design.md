## Context

Reflex 0.9 em `--backend-only` não instala bun nem compila o frontend: num teste local a partir de um estado limpo (18/12/2026), subiu em ~3 s, criou apenas `.web/backend` e respondeu 200 em `/ping` e `/_health`. A documentação de self-hosting do Reflex indica `REFLEX_DEPLOY_URL` (origem aceita no WebSocket `/_event`) e `REFLEX_SECRET_KEY` estável entre deploys.

## Decisions

- Runtime Python nativo do Render, alinhado à decisão "execução sem Docker"; o `Dockerfile` existente não é usado.
- `PYTHON_VERSION` 3.12, igual ao build da Netlify.
- Plano `free` como padrão do Blueprint; o usuário pode trocar no painel. O plano gratuito hiberna sem tráfego e a primeira requisição depois disso demora.
- Valores secretos só no painel do Render (`sync: false`); nada de valores no repositório.
- `COOKIE_SECURE=true` fixo no Blueprint, pois o site público usa HTTPS.

## Risks / Trade-offs

- Disco do Render é efêmero: uploads temporários (preparação de avatar/capa) só existem até o envio ao Cloudinary, o que já é o fluxo atual; banners e posts não gravam em disco.
- Hibernação do plano gratuito afeta a primeira carga; medir depois do deploy.
