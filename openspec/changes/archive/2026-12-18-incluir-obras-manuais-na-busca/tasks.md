# Tasks

## 1. Contrato local de pesquisa

- [x] 1.1 Estender `GET /media` com filtro textual opcional por título, mantendo paginação, busca por `identity_key` e exclusão de obras ocultas.
- [x] 1.2 Revisar o contrato para que a busca no servidor devolva candidatos suficientes para a relevância local sem exigir transferência do catálogo inteiro.

## 2. Busca da página inicial

- [x] 2.1 Consultar em paralelo provedores e catálogo Xano pelo termo submetido; mesclar por identidade e reaplicar relevância de título.
- [x] 2.2 Paginar resultados locais separadamente dos resultados dos provedores e não descartar resultados válidos quando uma origem falhar.
- [x] 2.3 Manter a entrada, resultados e paginação consistentes durante nova busca, edição do termo ou navegação.

## 3. Aceite e integração

- [x] 3.1 Validar comportamento para obra manual fora da primeira página, identidade duplicada, obra oculta e falha parcial de provedor/Xano; registrar comandos, resultados e limites. 18/12/2026: concluído. [Evidência](validation/publicacao-aceite-2026-12-18.md).
- [x] 3.2 Confirmar o destino Xano, preparar prévia limitada ao endpoint `GET /media` e solicitar aprovação específica antes de publicar; ler o contrato publicado de volta. 18/12/2026: concluído. [Evidência](validation/publicacao-aceite-2026-12-18.md).
- [x] 3.3 Confirmar na página inicial, em navegador, que a obra manual “homi arania” aparece ao pesquisar seu título e abre pelo ID interno. 18/12/2026: concluído. [Evidência](validation/publicacao-aceite-2026-12-18.md).
- [x] 3.4 Executar `openspec validate incluir-obras-manuais-na-busca --type change` e revisar o diff final.

## Evidências e limites

- Implementação local: `Codeboxd_main/state/social.py` consulta `/media` junto aos provedores, deduplica por `identity_key`, pagina resultados locais em separado e ignora cache para consultas textuais recentes. `xano/api/codeboxd/media_GET.xs` adiciona o filtro opcional por título e mantém os filtros e a paginação existentes.
- Validação OpenSpec: `openspec validate incluir-obras-manuais-na-busca --type change` passou em 2026-12-08.
- Não foram executados testes, compilação Reflex nem verificação em navegador nesta rodada. A alteração do contrato local ainda precisa ser publicada e lida de volta no destino Xano confirmado; portanto os aceites 3.1, 3.2 e 3.3 continuam abertos.

### Retomada e resultado relatado pelo usuario - 2026-12-08

- O usuario repetiu a busca por "homi arania" e informou que a obra continua ausente.
- A alteracao do cliente e o contrato Xano existem somente no workspace local; nao houve publicacao remota nesta rodada. Se o teste foi feito no site publicado, esse ambiente ainda nao recebeu a alteracao. Se foi feito localmente, ainda e necessario publicar o contrato `GET /media` no Xano usado pelo app.
- O arquivo `reflex.log` tem ultima gravacao em 2026-10-20, portanto nao fornece evidencia do processo usado no teste atual.
- Proximo passo: identificar se o teste foi local ou no site publicado; confirmar o workspace Xano e obter autorizacao especifica para publicar somente `GET /media`; depois ler o endpoint publicado e verificar busca e abertura da obra no navegador. Nao marcar os aceites 3.1-3.3 sem essas evidencias.

### Tarefa 3.1 — regressões locais de 17/12/2026

- Na branch `task/limpeza-base-20261217`, `.venv\Scripts\python.exe -m unittest tests.test_discovery tests.test_home_background` reproduziu 6 falhas em 28 testes. Cinco dependiam da disponibilidade do Xano e uma contava como duplicada a consulta textual distinta da leitura inicial.
- Os testes agora simulam o transporte e verificam uma leitura inicial compartilhada e uma consulta por título. Três novos casos cobrem “homi arania” na segunda página de candidatos com falha do provedor, preservação do ID interno na deduplicação e repetição da página local após erro do Xano sem perder o resultado externo.
- `.venv\Scripts\python.exe -m unittest tests.test_discovery tests.test_home_background tests.test_catalog_import_and_report_removal` passou nos 44 testes. Para obras ocultas, a verificação é estática no contrato local de `GET /media`, que aplica `moderation_hidden != true` junto ao filtro textual antes da paginação.
- As seis falhas locais foram resolvidas apenas nos testes. O aceite 3.1 segue aberto conforme a nota de 08/12 até comprovar a exclusão de obras ocultas no serviço. Sem publicação, leitura de volta ou aceite no navegador (3.2 e 3.3).
- Suíte completa na `.venv` com `python -m unittest discover -s tests` informou `Ran 820 tests` e `OK`. O pipeline PowerShell com `2>&1 | Select-Object -Last 25` retornou 1 apesar do resumo do unittest. `git diff --check` e `openspec validate incluir-obras-manuais-na-busca --type change` passaram.
- Após o merge do PR #47, as correções foram transferidas para `task/corrigir-falhas-busca-20261217`, criada diretamente de `origin/main` (`6cd7b2d`). A execução direta de `.venv\Scripts\python.exe -m unittest discover -s tests` confirmou 820 testes aprovados em 61,849 s, com código de saída 0.

### Tarefa 3.1 — validação local de 18/12/2026

- Na base `6b02945`, `.venv\Scripts\python.exe -m unittest discover -s tests` retornou `Ran 855 tests`, com 2 falhas e 1 erro. Nenhuma das seis falhas de busca reapareceu.
- Os dois subcasos de upload em `test_feed_navigation_performance` falharam e o teste de edição com imagem em `test_feed_list_workflows` apresentou erro. Os mesmos resultados ocorreram ao executar apenas esses dois testes. Com `CLOUDINARY_UPLOADS_ENABLED=false` somente no processo de diagnóstico, passaram os dois testes do feed e os 31 de `test_discovery` e `test_home_background`. Nenhum ajuste no feed ou na configuração local.
- A validação de obras ocultas continua limitada ao contrato local. Permanecem pendentes a confirmação remota, a publicação e o aceite no navegador.
