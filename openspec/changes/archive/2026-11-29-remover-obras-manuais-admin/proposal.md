## Why

A administradora precisa excluir obras cadastradas manualmente e obras de provedores, sem usar identificadores externos como chave. A listagem de livros tambem esconde falhas de Open Library quando nao ha resultados armazenados.

## What Changes

- Permitir exclusao confirmada de qualquer obra persistida pelo ID interno, preservando e bloqueando quando houver referencias de usuarios.
- Manter os controles em todos os cards e tornar a exclusao disponivel para obras manuais e de API salvas.
- Exibir falhas de busca/listagem Open Library tambem no estado vazio, preservando mensagens claras para timeout e rede indisponivel.
- Publicar somente `DELETE /admin/catalog/{id}` no Xano depois de aprovacao explicita; a publicacao foi confirmada sem alterar tabelas, outros endpoints ou registros.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `admin-catalog-management`: excluir qualquer registro persistido por ID interno e comunicar falhas de livros no estado vazio.

## Impact

Afeta estado/tela Reflex, busca Open Library, testes, contrato `DELETE /admin/catalog/{id}` e OpenSpec. O endpoint foi publicado apos aprovacao explicita; nenhum registro real foi alterado.
