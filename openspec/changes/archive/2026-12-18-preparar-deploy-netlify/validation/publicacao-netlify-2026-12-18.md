# Publicação no Netlify — 18/12/2026

- O usuário importou o repositório no Netlify (branch `main`), com `REFLEX_API_URL=https://codeboxd-backend.onrender.com` e nenhuma outra variável. Build e pasta publicada vieram do `netlify.toml`.
- URL publicada: `https://codeboxds.netlify.app`.
- O módulo de ambiente gerado aponta para o backend: `wss://codeboxd-backend.onrender.com/_event`, `https://codeboxd-backend.onrender.com/_upload` e `/ping`.
- `/termos`, `/privacidade`, `/login`, `/obra/278` e uma rota inexistente: HTTP 200 (a rota inexistente recebe o fallback da SPA, como configurado).
- Navegador automático (Chrome headless, 1440 px):
  - sem login, `/login` e `/obra/278` carregaram sem nenhuma requisição com falha nem erro no console;
  - com a conta de teste A (`@example.com`), o login levou para `/conta`, e `/feed`, `/mensagens`, `/perfil` e `/listas` carregaram sem mensagem de erro na tela;
  - única falha de rede: no feed, uma foto de perfil de um membro aponta para uma página de pesquisa do Google Imagens, e o navegador a bloqueia (`ERR_BLOCKED_BY_ORB`). Dado do membro, não defeito do deploy; registrado em `verificacoes-pos-lancamento`.
- Os headers de segurança do `netlify.toml` dependem do merge de `sec/documentos-legais-headers-20261218` e são conferidos na change `publicar-documentos-legais-headers` (2.2).
- O usuário relatou travamentos por limite do Xano depois da publicação; tratados na change `reduzir-429-xano-producao`.
