## 1. Chave vazada

- [x] 1.1 Conferir sem expor valores: o token TMDB de `aed4810` é diferente do atual e recebe 401 do TMDB; as contas 7 e 8 estão `disabled`. [Evidência](validation/execucao-2026-12-18.md).

## 2. Correções no app

- [x] 2.1 `stage_catalog_cover` exige admin, com teste (`tests/test_seguranca_auditoria.py`: sem admin, nada é lido nem gravado).
- [x] 2.2 Leitura limitada a 5 MB + 1 byte nos 5 pontos de upload, e limite de 20 envios a cada 10 min por membro no Cloudinary, com testes.
- [x] 2.3 `COOKIE_SECURE=true` no build da Netlify, com teste de configuração.

## 3. Xano

- [x] 3.1 Limites em posts, comentários, denúncias, conversas e cadastro, e boas-vindas só para admin; testes de contrato. O endpoint também ganhou a checagem de sessão revogada, exigida em toda rota com login (61 rotas).
- [x] 3.2 Publicar com backup, prévia e leitura de volta. [Evidência](validation/execucao-2026-12-18.md).
- [x] 3.3 Teste pela API depois de publicar: boas-vindas sem login recusado; publicar dentro do limite continua funcionando.

## 4. Fechamento

- [x] 4.1 Suíte completa (1024 OK) e `reflex compile` aprovados.
- [x] 4.2 Depois do deploy: `secure:!0` no bundle publicado e o fluxo de login funcionando no site. **20/12/2026:** o bundle publicado `assets/context-*.js` define o cookie `codeboxd_auth` com `secure:!0` e `sameSite:lax`; o login administrativo em `/admin/login` no site publicado criou sessão nova, aceita depois pelas rotas administrativas do Xano.

## 5. Achado durante a execução (fora do escopo, aguarda change própria)

- [x] 5.1 A função `Quick Start/enforce_role`, do modelo inicial do Xano, não recusou um membro comum no teste publicado. As rotas legadas `titulos` PATCH/DELETE dependem dela; o app não usa esse grupo. **20/12/2026: resolvido na change própria `proteger-rotas-legadas-titulos`** (checagem explícita de admin ativo; membro 403 e sem login 401 nas 4 rotas publicadas).
