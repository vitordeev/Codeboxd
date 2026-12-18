# Publicação e aceite — 18/12/2026

## 3.1 Comportamentos (testes locais)
`python -m unittest tests.test_discovery` com serviços reais desligados: 19 testes OK. Cobertura:
- obra manual fora da primeira página: `test_manual_search_paginates_candidates_after_provider_failure`;
- identidade duplicada entre catálogo local e provedor: `test_local_identity_wins_over_provider_duplicate` e `test_pagination_uses_submitted_query_and_deduplicates`;
- falha parcial de provedor ou do Xano: `test_manual_search_paginates_candidates_after_provider_failure` e `test_local_failure_keeps_provider_and_retries_same_local_page`;
- obra oculta: o contrato `GET /media` publicado mantém o filtro de obras ocultas do catálogo (conferido no código-fonte do endpoint).

Limite: testes com Xano simulado; o comportamento real foi conferido só para a obra manual abaixo.

## 3.2 Publicação no Xano
- Usuário autorizou fechar as changes em 18/12/2026 ("publique e arquive as changes").
- Backup fora do repositório; prévia com uma única atualização (`media` GET). Uma primeira tentativa de aplicação foi barrada pela trava do script (pasta de backup errada), sem publicar nada; duas prévias estouraram o tempo por instabilidade do Xano.
- Aplicado. Leitura de volta: 110 documentos antes e depois, só `media` GET alterado; diferenças restantes só de exportação (padrão vazio omitido em `identity_key` e `search`).
- API: `GET /media?search=homi arania` → obra 278 "homi arania".

## 3.3 Navegador (headless, app local em `localhost:3030`)
- Página inicial, 1440×900: pesquisar "homi arania" mostra o card da obra; clicar abre "Detalhes da obra" com "Filme · 2026 · homi arania".
- `/obra/278` em 1440×900 e 390×844: título visível, sem overflow horizontal, sem erros de página. Uma primeira tentativa mostrou "Não foi possível conectar" durante a instabilidade do Xano (a API direta falhou 1 em 3 chamadas no mesmo minuto); a nova tentativa passou.
