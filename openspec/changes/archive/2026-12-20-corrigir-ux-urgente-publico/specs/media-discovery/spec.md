## ADDED Requirements

### Requirement: Campo de busca estável durante a digitação
O campo de busca principal SHALL manter exatamente o que o membro digita, sem depender de resposta do servidor a cada tecla, e SHALL usar o termo digitado ao enviar a busca.

#### Scenario: Digitação rápida
- **WHEN** o visitante digita "Duna" no campo de busca
- **THEN** o campo mostra "Duna" e a busca enviada usa "Duna"
