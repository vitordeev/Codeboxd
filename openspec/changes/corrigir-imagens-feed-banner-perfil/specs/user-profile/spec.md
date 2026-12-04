## ADDED Requirements

### Requirement: Exibição do banner hospedado no Reflex
O perfil SHALL exibir um banner local existente usando o endpoint de uploads da instância atual e enquadrar a imagem na área de banner.

#### Scenario: Banner foi gravado em uma porta local anterior
- **WHEN** a URL salva identifica um arquivo de banner existente do perfil e aponta para uma porta local anterior
- **THEN** o perfil usa o endpoint atual para exibir o arquivo
