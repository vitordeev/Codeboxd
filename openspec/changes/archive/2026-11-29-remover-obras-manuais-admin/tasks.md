## 1. Contrato e implementacao local

- [x] 1.1 Confirmar inventario das referencias a `media` e ausencia previa de endpoint DELETE administrativo.
- [x] 1.2 Generalizar `DELETE /admin/catalog/{id}` para qualquer obra persistida, usando exclusivamente o ID interno; preservar sessao/admin e bloqueio por referencias conhecidas.
- [x] 1.3 Habilitar exclusao no card para qualquer registro salvo; manter confirmacao e atualizacao da lista sem reload.
- [x] 1.4 Cobrir obras manuais e de provedor, cancelamento, sucesso, erro de referencia e ID externo ausente.

## 2. Validacao e integracao

- [x] 2.1 Rodar testes pertinentes, `reflex compile --dry`, `git diff --check` e validar OpenSpec.
- [x] 2.2 Revisar contrato local e apresentar alvo/rota de Xano; parar antes de publicar.
- [x] 2.3 Depois de aprovacao/publicacao futura, avisar antes de criar obra manual descartavel; verificar exclusao e listagem sem usar dados reais. Validacao e aprovacao manual confirmadas pelo usuario em 29/11/2026.
- [x] 2.4 Validar visualmente no navegador e registrar resultado ou limitacao. Validacao e aprovacao manual confirmadas pelo usuario em 29/11/2026.
- [x] 2.5 Publicar, com aprovacao explicita, apenas o endpoint DELETE ausente e confirmar a definicao na branch ativa.
- [x] 2.6 Capturar a requisicao real no navegador e validar exclusao de obra manual e de API descartaveis com a conta admin; confirmar IDs internos e persistencia apos recarregar. Validacao e aprovacao manual confirmadas pelo usuario em 29/11/2026.

## 3. Consistencia de acoes na listagem

- [x] 3.1 Cards unicos e acoes visiveis em todas as paginas; edicao/exclusao locais cobertas em listagem inicial, busca e pagina posterior.
- [x] 3.2 Ajustar habilitacao da exclusao para toda obra persistida e retestar os caminhos da listagem.

## 4. Recuperar carregamento do catalogo

- [x] 4.1 Tirar a consulta opcional de identidade/perfil do caminho critico da listagem.
- [x] 4.2 Aplicar deadlines a Xano/provedores e feedback para erros e excecoes.
- [x] 4.3 Garantir limpeza de `catalog_loading` por `finally` e erro visivel.
- [x] 4.4 Cobrir timeouts, falha inesperada, quatro abas e complementacao externa simulada.
- [x] 4.5 Validar testes, compilacao e OpenSpec local; evidencias anteriores em `validation-carregamento-2026-11-28.md`.
- [x] 4.6 Validar Xano em leitura e navegador; nao executar escritas remotas. Validacao e aprovacao manual confirmadas pelo usuario em 29/11/2026.

## 5. Disponibilidade de livros

- [x] 5.1 Conferir parametros/formato da consulta Open Library com documentacao oficial e comparar o mapeamento.
- [x] 5.2 Exibir falha de Open Library mesmo quando nao houver obras salvas e a lista estiver vazia.
- [x] 5.3 Cobrir sucesso, formato invalido, falha de rede e timeout em busca/listagem de livros.
- [x] 5.4 Consultar Open Library e exercitar `search_one` em ambiente com rede; registrar status, tempo, formato e mapeamento.

Evidencias destas rodadas: `validation-livros-exclusao-2026-11-29.md`, `validation-endpoint-delete-2026-11-29.md`, `validation-publicacao-delete-2026-11-29.md` e `validation-aceite-usuario-2026-11-29.md`.
