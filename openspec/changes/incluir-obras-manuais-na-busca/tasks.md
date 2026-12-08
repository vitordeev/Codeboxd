# Tasks

## 1. Contrato local de pesquisa

- [x] 1.1 Estender `GET /media` com filtro textual opcional por título, mantendo paginação, busca por `identity_key` e exclusão de obras ocultas.
- [x] 1.2 Revisar o contrato para que a busca no servidor devolva candidatos suficientes para a relevância local sem exigir transferência do catálogo inteiro.

## 2. Busca da página inicial

- [x] 2.1 Consultar em paralelo provedores e catálogo Xano pelo termo submetido; mesclar por identidade e reaplicar relevância de título.
- [x] 2.2 Paginar resultados locais separadamente dos resultados dos provedores e não descartar resultados válidos quando uma origem falhar.
- [x] 2.3 Manter a entrada, resultados e paginação consistentes durante nova busca, edição do termo ou navegação.

## 3. Aceite e integração

- [ ] 3.1 Validar comportamento para obra manual fora da primeira página, identidade duplicada, obra oculta e falha parcial de provedor/Xano; registrar comandos, resultados e limites.
- [ ] 3.2 Confirmar o destino Xano, preparar prévia limitada ao endpoint `GET /media` e solicitar aprovação específica antes de publicar; ler o contrato publicado de volta.
- [ ] 3.3 Confirmar na página inicial, em navegador, que a obra manual “homi arania” aparece ao pesquisar seu título e abre pelo ID interno.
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
