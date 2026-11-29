# Validacao de livros e exclusao de obras

Data: 29/11/2026. Validacoes locais; nenhuma escrita ou publicacao remota.

## Causa e mudancas

- Na primeira tentativa, a consulta Open Library usou os parametros e o formato `docs` descritos pela API de busca, mas a chamada isolada terminou em `ConnectTimeout`. Essa tentativa nao demonstrava indisponibilidade do Open Library; uma verificacao live posterior bem-sucedida esta registrada abaixo.
- Quando a complementacao Open Library falhava com a lista Xano vazia, o estado preenchia `catalog_external_notice`, mas a pagina so mostrava o aviso dentro da secao de resultados. A falha ficava invisivel na lista vazia.
- O mapeamento de livros agora valida `docs`, cada documento e o identificador de obra Open Library; documentos malformados geram erro visivel em vez de uma falsa lista vazia. A pagina mostra o erro tambem quando nao existem resultados salvos.
- A exclusao estava limitada no estado, no card e no endpoint local a registros manuais. O fluxo agora aceita qualquer registro salvo com ID interno e continua bloqueando resultados externos ainda nao cadastrados. O endpoint local mantem verificacao de referencias e bloqueia a exclusao quando ha dependencias; nao apaga em cascata.

## Validacao local

- `.venv\\Scripts\\python.exe -m unittest tests.test_catalog tests.test_admin_manual_catalog_contract`: 28 testes aprovados.
- `.venv\\Scripts\\python.exe -m unittest tests.test_admin`: 40 testes aprovados. A suite realizou tentativas de provedores externos em testes existentes; houve `ConnectError` nos logs, tratados sem falha silenciosa.
- `.venv\\Scripts\\python.exe -m reflex compile --dry`: compilacao aprovada.
- `git diff --check`: aprovado; Git mostrou apenas avisos de conversao LF/CRLF.
- `openspec validate remover-obras-manuais-admin --type change`: aprovado.
- Casos simulados cobrem consulta/mapeamento correto, documentos malformados, resultado vazio, erro Open Library sem obras salvas, exclusao manual e de provedor pelo ID interno, cancelamento, atualizacao da lista e erro por referencias.

## Open Library live

- A busca isolada foi tentada; a conexao expirou (`ConnectTimeout`). Sem resposta HTTP, nao foi possivel conferir disponibilidade, latencia ou formato live atual. A implementacao foi comparada com a documentacao oficial da [Search API](https://openlibrary.org/dev/docs/api/search) e coberta por respostas simuladas.
- Atualizacao posterior em 29/11: uma nova requisicao direta a `search.json?q=harry+potter`, fora do sandbox, respondeu HTTP 200 em 1,424 s; JSON continha `docs` como lista com 100 resultados. O adaptador atual, executado no mesmo ambiente com `search_one("harry potter", "book")`, retornou 12 itens mapeados. A falha anterior e especifica do processo/ambiente sem rede; nao comprova formato incompativel nem indisponibilidade atual da API.

## Xano e navegador

- Contrato `DELETE /admin/catalog/{id}` publicado no workspace `147717`, branch `v1`, grupo `Codeboxd`, conforme `validation-publicacao-delete-2026-11-29.md`.
- A obra/registro Xano e o comportamento no navegador ainda nao foram validados com a conta admin.
- Nao foi criada nem excluida obra remota de teste; nao houve validacao no Xano ou navegador. Portanto, funcionamento real com a conta admin permanece pendente.

