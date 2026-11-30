## Why

A conta administradora possui foto no perfil principal, mas o cabecalho do painel ainda mostra as iniciais. O carregamento deve usar a mesma fonte e o mesmo formato do perfil principal para evitar divergencia.

## What Changes

- Carregar o perfil atual da administradora ao inicializar uma pagina protegida, usando `GET /profiles/{id}` e `profile.avatar_url` como a pagina principal.
- Exibir a mesma URL de foto no cabecalho, mantendo as iniciais como fallback.
- Atualizar a foto quando o menu de identidade for reaberto.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `admin-dashboard`: exigir que o avatar atual seja carregado e exibido no cabecalho sem precisar abrir o menu.

## Impact

Afeta o estado e o cabecalho Reflex das paginas administrativas, seus testes e a especificacao `admin-dashboard`. Nao requer alteracao de contrato Xano, tabelas, dados ou dependencias.
