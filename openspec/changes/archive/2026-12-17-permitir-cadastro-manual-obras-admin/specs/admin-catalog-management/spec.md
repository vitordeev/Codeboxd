## ADDED Requirements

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
