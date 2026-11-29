## Context

Consulte `proposal.md` e `specs/admin-catalog-management/spec.md`. `search_one` consulta Open Library e mapeia `payload.docs` para obras. A listagem mistura linhas persistidas do Xano com complementacao opcional. Resultados persistidos usam o ID interno; resultados externos sem ID permanecem apenas para exibicao. A rota DELETE foi publicada no grupo `Codeboxd`, branch live `v1`, depois de aprovacao explicita.

## Goals / Non-Goals

**Goals:** expor falhas de Open Library no estado vazio; excluir qualquer obra persistida por ID interno com confirmacao e bloqueio de referencias.

**Non-Goals:** alterar outros contratos Xano, apagar referencias em cascata, alterar rotas de interface ou usar IDs de APIs como chave.

## Decisions

- Manter parametros Open Library e o mapeamento atual, pois sao coerentes com a documentacao oficial; tornar tratamento de falha visivel no estado vazio e testar schema/erro.
- Diferenciar erro de provedor de resultado vazio. `catalog_external_notice` deve ser renderizado fora da condicao `catalog_items.length() > 0`.
- Permitir exclusao se o item tem ID interno persistido, sem exigir `external_source`, `external_id` ou chave `manual:`. Resultados externos efemeros sem ID permanecem sem mutacao.
- Preservar verificacoes de referencias em avaliacao/status, listas, posts e reports; nao cascatar dados.
- O endpoint `DELETE /admin/catalog/{id}` foi publicado como unico contrato novo no workspace `147717`, branch `v1`, grupo `Codeboxd`; recibo e releitura estao em `validation-publicacao-delete-2026-11-29.md`.
- A consulta live ao Open Library respondeu HTTP 200 e o adaptador atual mapeou 12 livros em uma execucao fora do sandbox. Falhas anteriores com `ConnectError` refletem tentativas em processo/ambiente sem conectividade e nao comprovam indisponibilidade do servico.

## Risks / Trade-offs

- A listagem real no navegador, com sessao administrativa, ainda precisa confirmar a experiencia visual e o comportamento de erros no ambiente de uso.
- A publicacao do DELETE confirma o contrato, mas nao substitui uma exclusao autenticada de obra descartavel e verificacao apos recarregar.

## Migration Plan

Sem deploy. O contrato DELETE foi publicado no Xano depois de mostrar o alvo e obter autorizacao. Nenhuma obra real foi alterada; validacao autenticada futura deve usar apenas registros descartaveis e avisar antes de excluir.
