## 1. Limpeza

- [x] 1.1 Inventariar contas e obras de teste e salvar backup das linhas afetadas fora do repositório; confirmar ausência de referências às obras.
- [x] 1.2 Suspender as contas 7, 9 e 12 por `PUT /admin/users/{id}/status`, com motivo, e confirmar por leitura independente.
- [x] 1.3 Excluir as obras 277 e 279 por `DELETE /admin/catalog/{id}` e confirmar por leitura independente.
- [x] 1.4 Registrar o resultado e validar a change.

Evidência 1.1 (17/12/2026): Metadata API — contas 7, 9 e 12 `active`; 8 e 43–51 `disabled`; obras 277 e 279 sem linhas em `user_media_interaction`, `user_media_list_status`, `user_list_item` e `post`. Backup salvo.

Evidência 1.2–1.4 (17/12/2026):

- Com a sessão admin real (conta 14), `PUT /admin/users/{7,9,12}/status` com `account_status=disabled` e motivo registrado. A Metadata API leu 7, 9 e 12 como `disabled`, e o `event_log` tem três novos `admin_account_status_changed` (ids 3789 a 3791).
- `DELETE /admin/catalog/277` e `DELETE /admin/catalog/279` foram executados. A leitura da tabela `media` não encontrou mais 277 nem 279; a 278 continua.
- Personas `cbvideo20261121_*` e contas de pessoas reais não foram alteradas.
