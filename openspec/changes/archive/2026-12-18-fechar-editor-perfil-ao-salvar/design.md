## Context

O diálogo usa `rx.dialog.root` não controlado. Os editores de post e lista já usam o padrão `open=<estado>` + `on_open_change=<handler>`.

## Goals / Non-Goals

**Goals:** fechar o diálogo somente após sucesso; manter aberto em erro.

**Non-Goals:** toasts ou novo layout; alteração do fluxo de upload.

## Decisions

- Seguir o padrão existente: `profile_editor_open: bool` e `set_profile_editor_open(value)`. Ao abrir, limpa `notice`; ao fechar manualmente, apenas fecha (a seleção preparada é preservada como antes).
- `save_profile` define `profile_editor_open=False` somente no ramo de sucesso, após atualizar `profile`.

## Risks / Trade-offs

- A mensagem "Perfil atualizado." deixa de ficar visível no diálogo fechado; o perfil atualizado na própria página serve de confirmação.
