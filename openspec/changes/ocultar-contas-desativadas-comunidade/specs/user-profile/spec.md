## ADDED Requirements

### Requirement: Perfis de contas desativadas ficam ocultos
A listagem pública de perfis e o perfil individual MUST NOT expor contas com status desativado.

#### Scenario: Lista da comunidade
- **WHEN** um visitante abre a comunidade ou a lista "Pessoas da comunidade"
- **THEN** contas desativadas não aparecem

#### Scenario: Link direto para um perfil desativado
- **WHEN** alguém abre `/perfil/{id}` de uma conta desativada
- **THEN** recebe "Perfil não encontrado."
