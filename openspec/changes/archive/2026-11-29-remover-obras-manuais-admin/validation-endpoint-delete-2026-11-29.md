# Diagnostico pre-publicacao do DELETE administrativo

Data: 29/11/2026. Esta nota registra a leitura somente de metadados anterior a publicacao; o recibo da publicacao aprovada esta em `validation-publicacao-delete-2026-11-29.md`.

## Evidencia do app local

- `AdminState.confirm_catalog_delete` chama `request('DELETE', f'/admin/catalog/{record_id}', group='social', token=token)`.
- `services/api.py` resolve `group='social'` para `XANO_SOCIAL_URL`; a base configurada aponta para o grupo `/api:codeboxd`. A URL completa foi omitida deste registro por ser especifica do projeto.
- O ID do card e convertido para string localmente; o contrato Xano espera parametro de caminho `int id` e localiza `media.id`.
- `services/api.py` transforma todo HTTP 404 na mensagem padrao `Conteúdo não encontrado.` e nao inclui o corpo original da resposta no `APIError`. Logo, a mensagem da tela nao diferencia rota ausente de registro ausente.
- Nao foi possivel capturar uma requisicao real do navegador nem obter ID de obra da resposta autenticada. Os logs locais disponiveis nao contem chamadas de exclusao.

## Evidencia Xano

- Leitura autenticada do endpoint de metadados `/workspace/147717/branch`: HTTP 200; somente a branch `v1` aparece e esta `live: true`.
- Leitura `/workspace/147717/multidoc?env=false&records=false`: HTTP 200.
- A URL-base do app usa `/api:codeboxd`, e os contratos publicados de catalogo reportam `api_group = Codeboxd` nessa mesma base.
- Na leitura anterior a publicacao, os contratos encontrados eram `GET /admin/catalog`, `POST /admin/catalog` e `PUT /admin/catalog/{id}`; o DELETE estava ausente.
- O contrato publicado de cadastro aceita `external_source = manual`; a tabela `media` declara `external_source` e `external_id` opcionais. Isso confirma suporte contratual para persistencia manual, mas nao prova se um registro especifico existe ou seu ID.
- Dry-run do arquivo local `xano/api/codeboxd/admin_catalog_id_DELETE.xs`: HTTP 200, `has_records=false`, `has_env=false`, sem warnings/erros; operacao proposta: criar `admin/catalog/{id} DELETE`. Nenhuma mutacao foi feita.

## Causa comprovada e pendencias

- Antes da publicacao, o app apontava para a base/grupo corretos, mas a rota DELETE estava ausente na branch. Esse descompasso explicava o 404 exibido para qualquer obra, sem depender da origem.
- O endpoint foi publicado depois de aprovacao explicita; resultado e releitura estao em `validation-publicacao-delete-2026-11-29.md`.
- Consulta da tabela/registro e captura da requisicao real continuam pendentes por falta da sessao admin do app nesta execucao. Validacao no navegador continua pendente.
- Nenhuma obra de teste foi criada ou excluida. Antes da exclusao de qualquer registro de teste, o usuario sera avisado.

