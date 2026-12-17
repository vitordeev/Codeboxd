## ADDED Requirements

### Requirement: Banner de perfil persistido
O sistema SHALL armazenar o banner do perfil em hospedagem externa de imagens e persistir sua URL no perfil do usuário, de modo que ele continue disponível após reinícios ou novas publicações do servidor da aplicação.

#### Scenario: Dono envia um banner
- **WHEN** o dono do perfil envia uma imagem válida de até 5 MB como banner e salva o perfil
- **THEN** a imagem é hospedada externamente, a URL é gravada no perfil e o banner aparece após recarregar a página

#### Scenario: Dono remove o banner
- **WHEN** o dono do perfil remove o banner e salva
- **THEN** o perfil passa a exibir o fundo padrão e a URL do banner fica vazia

#### Scenario: Visitante abre o perfil
- **WHEN** outra pessoa abre um perfil com banner
- **THEN** o banner é exibido a partir da URL persistida
