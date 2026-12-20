## ADDED Requirements

### Requirement: Perfis sem usuário ativo ficam ocultos
A listagem pública de perfis MUST incluir apenas perfis cujo usuário existe e não está desativado.

#### Scenario: Perfil cujo usuário foi apagado
- **WHEN** a tabela de perfis tem uma linha cujo `user_id` não corresponde a nenhum usuário
- **THEN** essa linha não aparece na comunidade
