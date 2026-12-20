## ADDED Requirements

### Requirement: Carregamento visual das imagens do perfil sem citar o provedor
Ao escolher ou salvar a foto de perfil ou o banner, o editor SHALL mostrar um indicador de carregamento até a imagem estar pronta e MUST NOT exibir mensagens que citem o provedor de armazenamento.

#### Scenario: Escolher uma nova foto de perfil
- **WHEN** o dono do perfil escolhe uma foto válida
- **THEN** vê um círculo de carregamento e depois a prévia da foto, sem aviso sobre o envio ao provedor

#### Scenario: Salvar o perfil com imagem nova
- **WHEN** o dono do perfil clica em Salvar perfil
- **THEN** o botão mostra o carregamento e fica desativado até o salvamento terminar
