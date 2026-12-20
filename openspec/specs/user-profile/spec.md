# user-profile Specification

## Purpose

Definir como os usuários possuem e gerenciam perfis públicos no Codeboxd, permitindo a identificação, apresentação de informações pessoais e visualização de suas atividades na plataforma.

## Requirements

### Requirement: Public user profile

The system SHALL provide each registered user with a public profile.

The public profile SHALL identify the user by their username.

#### Scenario: Viewing a user profile

- **WHEN** a user accesses another user's profile
- **THEN** the system SHALL display the public information associated with that profile

### Requirement: Profile information
The system SHALL allow users to maintain public profile information.

Profile information SHALL support:

- Username
- Display name
- Biography
- Profile image

New profile images MUST be uploaded to Cloudinary using server-side credentials, and the profile record MUST store only the resulting HTTPS image URL. Existing profile image URLs MUST remain readable until a separately approved migration. Missing or failed image URLs MUST show a safe fallback.

#### Scenario: Updating profile information
- **WHEN** an authenticated user provides valid profile information
- **THEN** the system SHALL update the user's public profile

#### Scenario: Uploading a new profile image
- **WHEN** an authenticated user uploads a valid profile image
- **THEN** the system stores and displays the Cloudinary HTTPS URL without exposing Cloudinary credentials

#### Scenario: Viewing profile information
- **WHEN** a user accesses a public profile
- **THEN** the system SHALL display the available public profile information

#### Scenario: Profile image missing or unavailable
- **WHEN** a profile image URL is absent or cannot be loaded
- **THEN** the system displays a safe default avatar

### Requirement: User activity display

The system SHALL allow a user's profile to display activities associated with that user.

Activities MAY include media interactions, reviews, posts and lists.

#### Scenario: Viewing user activity

- **WHEN** a user accesses a profile with recorded activities
- **THEN** the system SHALL display the activities associated with that profile

### Requirement: User profile statistics

The system SHALL display summary statistics related to a user's media activity.

The statistics SHALL only include information available within the Codeboxd platform.

#### Scenario: Viewing profile statistics

- **WHEN** a user accesses a profile
- **THEN** the system SHALL display the available summary statistics for that user

### Requirement: Profile ownership

The system SHALL allow authenticated users to modify their own profile information.

The system SHALL prevent users from modifying the profile information of another user.

#### Scenario: Editing own profile

- **WHEN** an authenticated user edits their own profile
- **THEN** the system SHALL allow the profile information to be updated

#### Scenario: Editing another user's profile

- **WHEN** an authenticated user attempts to modify another user's profile
- **THEN** the system SHALL deny the modification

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

### Requirement: Editor de perfil fecha após salvar
O sistema SHALL fechar o diálogo "Editar perfil" automaticamente quando o perfil for salvo com sucesso e SHALL mantê-lo aberto, com a mensagem de erro, quando o salvamento falhar.

#### Scenario: Salvamento bem-sucedido
- **WHEN** o dono do perfil clica em "Salvar perfil" e a API confirma a atualização
- **THEN** o diálogo fecha e a página exibe os dados atualizados do perfil

#### Scenario: Salvamento com erro
- **WHEN** o nome de usuário é inválido ou a API recusa a atualização
- **THEN** o diálogo permanece aberto exibindo a mensagem de erro

### Requirement: Exibição do banner hospedado no Reflex
O perfil SHALL exibir um banner local existente usando o endpoint de uploads da instância atual e enquadrar a imagem na área de banner.

#### Scenario: Banner foi gravado em uma porta local anterior
- **WHEN** a URL salva identifica um arquivo de banner existente do perfil e aponta para uma porta local anterior
- **THEN** o perfil usa o endpoint atual para exibir o arquivo

### Requirement: Foto e banner preparados ao escolher
O editor de perfil SHALL preparar a foto de perfil e o banner assim que o membro os escolhe pela câmera ou pela galeria, sem passo extra, e SHALL enviá-los ao salvar o perfil.

#### Scenario: Escolher e salvar
- **WHEN** o membro escolhe uma foto e clica em "Salvar perfil"
- **THEN** a foto é enviada e passa a aparecer no perfil, também depois de recarregar a página

### Requirement: Carregamento visual das imagens do perfil sem citar o provedor
Ao escolher ou salvar a foto de perfil ou o banner, o editor SHALL mostrar um indicador de carregamento até a imagem estar pronta e MUST NOT exibir mensagens que citem o provedor de armazenamento.

#### Scenario: Escolher uma nova foto de perfil
- **WHEN** o dono do perfil escolhe uma foto válida
- **THEN** vê um círculo de carregamento e depois a prévia da foto, sem aviso sobre o envio ao provedor

#### Scenario: Salvar o perfil com imagem nova
- **WHEN** o dono do perfil clica em Salvar perfil
- **THEN** o botão mostra o carregamento e fica desativado até o salvamento terminar

### Requirement: Perfis de contas desativadas ficam ocultos
A listagem pública de perfis e o perfil individual MUST NOT expor contas com status desativado.

#### Scenario: Lista da comunidade
- **WHEN** um visitante abre a comunidade ou a lista "Pessoas da comunidade"
- **THEN** contas desativadas não aparecem

#### Scenario: Link direto para um perfil desativado
- **WHEN** alguém abre `/perfil/{id}` de uma conta desativada
- **THEN** recebe "Perfil não encontrado."

### Requirement: Perfis sem usuário ativo ficam ocultos
A listagem pública de perfis MUST incluir apenas perfis cujo usuário existe e não está desativado.

#### Scenario: Perfil cujo usuário foi apagado
- **WHEN** a tabela de perfis tem uma linha cujo `user_id` não corresponde a nenhum usuário
- **THEN** essa linha não aparece na comunidade
