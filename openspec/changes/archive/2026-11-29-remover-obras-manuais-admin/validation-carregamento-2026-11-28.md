# Diagnostico e correcao do carregamento do catalogo

Data: 28/11/2026. Diagnostico local; nenhuma escrita ou mutacao remota.

## Causa local encontrada

- A mudanca recente do avatar passou a chamar `GET /profiles/{id}` dentro de `_require_admin`, antes de chamar `/admin/catalog`. Essa consulta visual era um passo serial e estava sob o mesmo `catalog_loading`, atrasando a lista.
- `services/api.py` tinha timeouts HTTP de conexao/leitura, mas nenhum prazo total envolvendo a chamada e os retries. Um servidor que continuasse enviando dados sem exceder o limite de inatividade poderia manter a requisição aberta.
- `_load_catalog` ja usava `finally` para limpar `catalog_loading`, mas so capturava `APIError`; excecoes inesperadas ficavam sem mensagem para a pessoa usuaria.
- Nao ha repeticao de `on_load`: cada rota de catalogo registra um evento especifico uma vez. O codigo de cards e cadastro manual nao alterou `_fetch_catalog` nem sua consulta ao Xano.
- A conectividade real do Xano nao foi comprovada nesta sessao; a causa acima explica o bloqueio/espera local e a falta de feedback, mas nao identifica o estado atual do servidor remoto.

## Mudancas

- A carga de catalogo deixou de esperar pela consulta opcional do perfil; o avatar e carregado depois de atualizar a lista e limpar o spinner.
- Xano tem deadline total de 20 s por chamada, incluindo retries. Cada requisicao HTTP de provedor tem deadline de 12 s, e a operacao composta da listagem tem limite de 55 s.
- Timeout Xano/provider retorna erro claro. Timeout global e excecao inesperada deixam o loading falso e apresentam mensagem sem detalhes internos.
- As linhas Xano sao publicadas no estado antes da complementacao opcional, e essa complementacao tem limite proprio de 25 s; timeout externo mantem as obras ja carregadas visiveis.
- Os controles editar/excluir seguem visiveis em todos os cards, com habilitacao conforme ID interno e origem; confirmacao e atualizacao da lista sem reload preservadas.

## Validacao local

- `python -m unittest tests.test_admin tests.test_admin_manual_catalog_contract tests.test_api_rate_limit tests.test_kitsu tests.test_catalog_import_and_report_removal`: 82 testes aprovados.
- Inclui timeout Xano/provider simulado, timeout total de tela, excecao inesperada, avatar opcional fora do caminho critico, preservacao de linhas Xano se complemento expirar e edicao/exclusao em listagem inicial, busca e pagina posterior.
- Os testes das quatro abas passam; alguns testes existentes fazem buscas externas, cujas tentativas registraram `ConnectError` localmente. Os registros Xano simulados continuaram sendo exibidos.
- `.venv\\Scripts\\python.exe -m reflex compile --dry`: compilacao aprovada.
- `openspec validate remover-obras-manuais-admin --type change` e `git diff --check`: aprovados; diff check mantem avisos de LF/CRLF existentes.

## Xano e navegador

- Nenhuma chamada autenticada de leitura ao Xano foi executada nesta rodada; nenhuma escrita remota ocorreu.
- Nenhuma validacao visual no navegador foi realizada. Esses itens permanecem abertos.
