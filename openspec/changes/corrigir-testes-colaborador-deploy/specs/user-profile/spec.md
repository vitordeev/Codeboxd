## ADDED Requirements

### Requirement: Foto e banner preparados ao escolher
O editor de perfil SHALL preparar a foto de perfil e o banner assim que o membro os escolhe pela câmera ou pela galeria, sem passo extra, e SHALL enviá-los ao salvar o perfil.

#### Scenario: Escolher e salvar
- **WHEN** o membro escolhe uma foto e clica em "Salvar perfil"
- **THEN** a foto é enviada e passa a aparecer no perfil, também depois de recarregar a página
