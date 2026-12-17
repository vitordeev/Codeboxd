## Why

O aceite de navegador de 17/12/2026 mostrou que rotas dinâmicas (`/obra/[media_id]`, `/perfil/[profile_id]`) não têm arquivo estático próprio: o documento volta como 404 e a página só aparece porque o cliente renderiza o fallback. No Netlify o mesmo aconteceria, com status 404 para links compartilhados e indexação. O `netlify.toml` atual não tem regra de reescrita.

## What Changes

- Acrescentar ao `netlify.toml` uma reescrita `/*` → `/404.html` com status 200. O Reflex copia o fallback SPA para `404.html` em toda exportação (`reflex/utils/build.py`), então o destino existe sempre. Arquivos estáticos existentes continuam tendo prioridade (regra sem `force`).
- Cobrir a regra com teste local que lê o `netlify.toml`.

## Capabilities

Ajuste de configuração de hospedagem, sem mudança de requisito do produto; specs dispensadas com `skip_specs: true`.

## Impact

Somente `netlify.toml`, um teste novo e o registro em `openspec/`. Não publica nada; a verificação no site publicado fica com `preparar-deploy-netlify` 3.2.
