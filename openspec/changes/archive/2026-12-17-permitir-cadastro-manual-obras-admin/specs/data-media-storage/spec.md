## ADDED Requirements

### Requirement: Identidade interna para obra sem provedor
O sistema MUST aceitar obras cadastradas manualmente sem `external_source` e `external_id`, mantendo categoria, metadados e identidade interna única. Obras provenientes de provedores MUST continuar preservando sua fonte e ID externos.

#### Scenario: Persistir obra manual
- **WHEN** uma obra sem provedor externo é cadastrada por uma administradora
- **THEN** a mídia mantém seu ID e categoria internos e os campos externos ficam nulos

#### Scenario: Persistir obra de provedor
- **WHEN** uma obra é cadastrada por um provedor externo
- **THEN** a fonte e o identificador externos continuam associados à identidade persistida
