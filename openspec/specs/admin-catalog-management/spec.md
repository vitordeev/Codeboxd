# admin-catalog-management Specification

## Purpose

Organiza a consulta e a manutenção administrativa do catálogo do Codeboxd por tipo de obra, preservando a identidade dos registros e as integrações existentes.

## Requirements

### Requirement: Seções de catálogo por tipo
O sistema MUST oferecer seções administrativas distintas para filmes, séries, livros e animes, usando os registros existentes no catálogo.

#### Scenario: Administradora abre uma seção
- **WHEN** uma administradora seleciona um tipo de obra
- **THEN** o sistema apresenta registros daquele tipo e permite pesquisar e filtrar os resultados

#### Scenario: Seção sem resultados
- **WHEN** nenhum registro corresponde à busca ou aos filtros
- **THEN** o sistema informa que não há resultados e permite alterar os critérios

### Requirement: Acesso autorizado ao catálogo administrativo
O sistema MUST verificar no backend o papel administrativo antes de consultar ou modificar dados do catálogo por meio da área de gerenciamento.

#### Scenario: Pessoa sem autorização solicita uma operação
- **WHEN** uma pessoa sem papel administrativo tenta acessar uma operação do catálogo administrativo
- **THEN** o sistema rejeita a solicitação e não altera nem revela dados restritos

### Requirement: Corrigir registros existentes
O sistema MUST permitir que uma administradora autorizada consulte e corrija campos administrativos suportados de um registro existente sem alterar sua identidade ou suas referências externas. O sistema MUST validar os dados antes de salvar.

#### Scenario: Correção válida
- **WHEN** uma administradora salva alterações válidas em uma obra existente
- **THEN** o sistema atualiza o registro e informa o resultado

#### Scenario: Dados inválidos
- **WHEN** os dados enviados não passam pela validação
- **THEN** o sistema informa os campos inválidos e preserva o registro anterior

### Requirement: Evitar duplicatas no catálogo
O sistema MUST verificar a identidade externa e o tipo da obra antes de cadastrar qualquer registro novo pela área administrativa, reutilizando o registro correspondente quando ele já existir.

#### Scenario: Obra já cadastrada
- **WHEN** a administradora tenta adicionar uma obra com identidade externa já registrada para aquele tipo
- **THEN** o sistema evita a duplicação e direciona para o registro existente

#### Scenario: Obra ainda não cadastrada
- **WHEN** a identidade externa e o tipo não correspondem a um registro existente
- **THEN** o sistema permite criar o registro somente após validar os campos exigidos

### Requirement: Excluir logicamente obra removida por moderacao
Uma obra removida por decisao administrativa MUST deixar de aparecer no catalogo publico e MUST deixar de aceitar novas interacoes/listas. A remocao MUST preservar o registro, as referencias historicas de usuarios, o report e sua auditoria; a area administrativa MUST identificar a obra como removida.

#### Scenario: Obra reportada e removida
- **WHEN** uma administradora confirma a remocao da obra vinculada a um report
- **THEN** a obra desaparece de buscas e selecoes publicas, referencias historicas permanecem consistentes e o report continua consultavel

#### Scenario: Usuario tenta criar nova referencia a obra removida
- **WHEN** uma pessoa tenta avaliar, listar ou vincular uma obra removida
- **THEN** o backend rejeita a nova referencia sem apagar dados historicos existentes

### Requirement: Paginacao ampliada nas abas de filmes, series e animes
As abas administrativas de filmes, series, livros e animes MUST apresentar ate 35 resultados por pagina, preservando busca, identidade e paginacao dos registros cadastrados. Quando series, animes ou livros tiverem menos de 35 registros cadastrados, a primeira pagina MUST complementar a exibicao com resultados reais de TMDB, Kitsu ou Open Library, respectivamente, sem gravar esses resultados. Resultados externos MUST NOT receber uma etiqueta de "nao cadastrado" nem acao de edicao de registro salvo. A administracao MUST NOT oferecer uma acao de importacao/completamento em lote.

#### Scenario: Existem ao menos 35 obras na categoria
- **WHEN** uma administradora abre a primeira pagina de qualquer categoria com pelo menos 35 registros correspondentes
- **THEN** a secao apresenta 35 registros reais e mantem a paginacao para os demais

#### Scenario: Existem menos de 35 obras na categoria
- **WHEN** a categoria ou o resultado da busca contem menos de 35 registros
- **THEN** series, animes e livros completam a exibicao com resultados externos ate 35, enquanto filmes apresentam apenas os registros existentes

#### Scenario: Resultado externo e somente para consulta
- **WHEN** uma obra vem do provedor externo
- **THEN** a interface apresenta a obra sem etiqueta de cadastro, nao permite edita-la como registro persistido e nao a grava no catalogo

#### Scenario: Aba aberta sem acao de importacao
- **WHEN** a administradora abre series, animes ou livros
- **THEN** o sistema consulta candidatos externos para exibicao sem criar registros ou oferecer importacao em lote

#### Scenario: Categoria nao incluida no aumento
- **WHEN** a administradora abre a aba de filmes
- **THEN** a pagina mantem ate 35 registros cadastrados e nao consulta resultados externos

#### Scenario: Navegacao por categoria sem abas duplicadas
- **WHEN** a administradora abre uma categoria do catalogo
- **THEN** as categorias sao acessadas pela navegacao lateral, sem uma segunda fileira de abas no topo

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

### Requirement: Cloudinary covers for manually registered works
The administrative catalog MUST allow an administrator to upload a cover for a manually registered work to Cloudinary. The catalog record MUST store only the resulting HTTPS image URL. Existing covers and provider-sourced artwork MUST remain unchanged unless separately migrated.

#### Scenario: Creating a manual work with a cover
- **WHEN** an administrator submits a valid cover image for a new manual work
- **THEN** the system stores the image in Cloudinary and sends its HTTPS URL with the catalog record

#### Scenario: Updating a manual work cover
- **WHEN** an administrator replaces the cover of a persisted manual work
- **THEN** the system stores the new Cloudinary HTTPS URL and keeps the prior record unchanged if upload or save fails

#### Scenario: Cover missing or unavailable
- **WHEN** a catalog cover URL is absent or cannot be loaded
- **THEN** the administrative catalog displays a safe default cover

#### Scenario: Provider-sourced artwork
- **WHEN** a work's cover comes from TMDB, Jikan, Kitsu, or Open Library
- **THEN** the system preserves and displays the provider URL without uploading it to Cloudinary

### Requirement: Cadastrar obra manualmente
Uma administradora autorizada MUST poder cadastrar filme, série, anime ou livro informando os metadados disponíveis, sem escolher um provedor nem fornecer ID externo. O servidor MUST gerar identidade interna única e manter autenticação, autorização e validação dos campos.

#### Scenario: Cadastro manual válido
- **WHEN** a administradora escolhe o modo manual, informa título e categoria e envia campos opcionais válidos
- **THEN** a obra é persistida sem identidade externa e aparece no catálogo pelo ID interno

#### Scenario: Identificador externo ausente no modo manual
- **WHEN** a administradora salva no modo manual sem ID externo
- **THEN** o cadastro não exige nem inventa ID de TMDB, Jikan, Kitsu ou Open Library

#### Scenario: Fonte externa continua validada
- **WHEN** a administradora escolhe um provedor externo
- **THEN** o sistema mantém validação de categoria, provedor e ID e reaproveita uma identidade externa já cadastrada

#### Scenario: Cadastro manual com dados inválidos ou sem autorização
- **WHEN** o título, ano, URL da capa ou permissão administrativa não atende às regras
- **THEN** o backend rejeita o pedido sem criar uma obra

### Requirement: Rotas legadas de títulos exigem administração ativa
O backend MUST recusar criação, edição e exclusão na tabela legada `titulos` para quem não for administrador com conta ativa, antes de qualquer gravação.

#### Scenario: Membro comum tenta apagar um título
- **WHEN** um membro logado chama DELETE em `titulos/{id}`
- **THEN** a resposta é 403 e nenhum registro é alterado

#### Scenario: Visitante sem login
- **WHEN** um cliente sem sessão chama uma rota de escrita de `titulos`
- **THEN** a resposta é 401

### Requirement: Preparar capa exige administração
O backend MUST conferir a sessão de administração antes de ler ou gravar a capa preparada de uma obra manual.

#### Scenario: Visitante sem login
- **WHEN** um cliente sem sessão de admin chama a preparação de capa
- **THEN** nenhum arquivo é lido ou gravado
