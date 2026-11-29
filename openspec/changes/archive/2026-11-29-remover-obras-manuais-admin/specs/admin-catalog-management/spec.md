## ADDED Requirements

### Requirement: Excluir obra persistida pelo ID interno
O painel MUST permitir que a administradora exclua qualquer obra persistida no catalogo, manual ou originada de provedor, somente apos confirmacao explicita. O cliente MUST identificar o registro pelo ID interno do Xano, sem exigir fonte ou ID externo. A operacao MUST ser autorizada no backend, informar sucesso/erro e atualizar a listagem sem reload. O backend MUST bloquear exclusao quando houver interacoes/avaliacoes, status de acompanhamento, itens de lista, publicacoes ou reports direcionados a obra; MUST NOT apagar dependencias em cascata.

#### Scenario: Exclusao confirmada de obra manual
- **WHEN** a administradora confirma a exclusao de uma obra manual persistida sem referencias
- **THEN** o backend exclui pelo ID interno e a listagem remove a obra

#### Scenario: Exclusao confirmada de obra de provedor
- **WHEN** a administradora confirma a exclusao de uma obra de provedor persistida sem referencias
- **THEN** o backend exclui pelo ID interno sem depender dos campos de identidade externa e a listagem remove a obra

#### Scenario: Cancelamento da confirmacao
- **WHEN** a administradora cancela a confirmacao
- **THEN** a obra permanece intacta e nenhuma requisicao DELETE e enviada

#### Scenario: Obra possui referencias
- **WHEN** a administradora tenta excluir uma obra referenciada por atividade, lista, publicacao ou report
- **THEN** o backend bloqueia a exclusao, preserva a obra e as referencias e informa o motivo

#### Scenario: Resultado externo ainda nao persistido
- **WHEN** uma obra de provedor aparece apenas como sugestao e nao possui ID interno
- **THEN** o controle de exclusao fica visivel, mas desabilitado, sem enviar requisicao

#### Scenario: Acoes em todas as paginas da listagem
- **WHEN** a administradora navega entre listagem inicial, busca e paginas seguintes
- **THEN** todos os registros persistidos exibem o mesmo card e controles de edicao/exclusao

### Requirement: Erro de livros visivel sem resultados
A listagem e pesquisa de livros MUST distinguir lista vazia de falha do Open Library. Se a fonte externa falhar ou exceder o tempo limite e nao houver obra persistida, o painel MUST mostrar uma mensagem clara e recuperavel mesmo quando `catalog_items` estiver vazio. A falha do provedor MUST NOT ser apresentada como sucesso de uma pesquisa sem resultados.

#### Scenario: Open Library falha e lista Xano vazia
- **WHEN** a consulta de livros ao Xano nao retorna obras e Open Library retorna erro de rede, HTTP ou formato
- **THEN** o painel exibe aviso de falha da fonte no estado vazio e permite tentar novamente

#### Scenario: Open Library excede deadline
- **WHEN** a chamada de livros excede o prazo total
- **THEN** o loading termina e o aviso de timeout aparece mesmo sem itens

#### Scenario: Open Library responde com documentos validos
- **WHEN** a API retorna JSON com `docs` contendo identificador, titulo e campos opcionais de obra
- **THEN** o adaptador mapeia os documentos e apresenta os livros na listagem/pesquisa
