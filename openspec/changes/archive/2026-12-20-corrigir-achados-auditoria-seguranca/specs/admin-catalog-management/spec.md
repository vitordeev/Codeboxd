## ADDED Requirements

### Requirement: Preparar capa exige administração
O backend MUST conferir a sessão de administração antes de ler ou gravar a capa preparada de uma obra manual.

#### Scenario: Visitante sem login
- **WHEN** um cliente sem sessão de admin chama a preparação de capa
- **THEN** nenhum arquivo é lido ou gravado
