## Why

A auditoria de 18/12/2026 apontou que o cadastro não registra aceite dos Termos e da Política, que o login não limita tentativas (força bruta) e que o backend Reflex aceita websocket de qualquer origem.

## What Changes

- Cadastro com checkbox obrigatório, não pré-marcado, de aceite dos Termos e da Política. O Xano grava a versão e a data/hora do aceite e recusa cadastro sem aceite.
- Login com limite: após 5 falhas seguidas, a conta fica bloqueada para login por 15 minutos, com mensagem genérica e registro do evento. O sucesso zera o contador.
- CORS do Reflex restrito ao domínio do frontend (`REFLEX_DEPLOY_URL`), mantendo `localhost` no desenvolvimento.

## Capabilities

### New Capabilities

### Modified Capabilities
- `user-authentication`: aceite no cadastro e limite de tentativas de login.

## Impact

Xano: tabela `user` (campos de aceite e de tentativas), `auth/signup` POST e `auth/login` POST. Reflex: formulário e estado de cadastro, `rxconfig.py`. Depende de `publicar-documentos-legais-headers` para os links e a versão.
