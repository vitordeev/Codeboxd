## Context

Veja `proposal.md` e a delta `specs/admin-dashboard/spec.md`. A pagina principal le `GET /profiles/{id}` e `data['profile']['avatar_url']`. A implementacao anterior no admin usava `/admin/me`, formato superior e `catalog.safe_url`, descartando URLs que nao fossem HTTPS. O campo persistido fica em `profile.avatar_url` no Xano. O formulario atual recebe uma URL; o Cloudinary localizado no codigo atende banners/imagens, nao esse campo. A URL concreta salva na conta real nao foi consultada nesta sessao.

## Goals / Non-Goals

**Goals:** buscar o mesmo perfil pelo mesmo endpoint, formato e tratamento de URL usados na pagina principal, apos validar a sessao administrativa.

**Non-Goals:** alterar o contrato Xano, tabelas, editor de perfil ou cabecalho visual.

## Decisions

- Consultar `GET /profiles/{id}` e extrair `profile.avatar_url`, reutilizando o endpoint/formato que ja alimenta o perfil principal.
- Preservar o texto da URL sem aplicar `catalog.safe_url`, para manter paridade com a pagina principal.
- Validar que o `profile.user_id` corresponde ao administrador autenticado; manter fallback por iniciais se a consulta falhar ou nao houver foto.
- Continuar atualizando a identidade ao abrir o menu.

## Risks / Trade-offs

- URL/protocolo da conta real e resposta remota nao foram lidos; validar em sessao autenticada no Xano e navegador.
- O endpoint de perfil tambem retorna interacoes e relacionamentos; somente o objeto `profile` e usado no cabecalho.

## Migration Plan

Sem migracao ou publicacao Xano. Reverter a mudanca local do estado retorna ao endpoint administrativo anterior.
