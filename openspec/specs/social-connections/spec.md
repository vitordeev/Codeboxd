# social-connections Specification

## Purpose

Definir como os usuários estabelecem conexões sociais no Codeboxd por meio das funcionalidades de seguir e deixar de seguir outros usuários.

## Requirements

### Requirement: Follow users

The system SHALL allow authenticated users to follow other registered users.

#### Scenario: Successfully following a user

- **WHEN** an authenticated user chooses to follow another registered user
- **THEN** the system SHALL create a connection between the follower and the followed user

### Requirement: Prevent duplicate follows

The system SHALL prevent a user from following the same user more than once.

#### Scenario: Attempting to follow an already followed user

- **WHEN** a user attempts to follow another user they already follow
- **THEN** the system SHALL prevent the creation of a duplicate connection

### Requirement: Unfollow users

The system SHALL allow authenticated users to stop following users they currently follow.

#### Scenario: Successfully unfollowing a user

- **WHEN** an authenticated user chooses to unfollow a user they currently follow
- **THEN** the system SHALL remove the connection between the two users

### Requirement: View followers

The system SHALL allow users to view the users who follow a public profile.

#### Scenario: Viewing followers

- **WHEN** a user accesses the followers section of a profile
- **THEN** the system SHALL display the available users following that profile

### Requirement: View followed users

The system SHALL allow users to view the users followed by a public profile.

#### Scenario: Viewing followed users

- **WHEN** a user accesses the following section of a profile
- **THEN** the system SHALL display the available users followed by that profile

### Requirement: Prevent self-following

The system SHALL prevent a user from following their own profile.

#### Scenario: Attempting to follow own profile

- **WHEN** an authenticated user attempts to follow their own profile
- **THEN** the system SHALL deny the connection

### Requirement: Confirmed idempotent follow actions
O sistema SHALL normalizar IDs e confirmar o estado real da conexão sem criar
duplicatas. Erros SHALL ser apresentados sem alterar o estado confirmado.

#### Scenario: Repeated follow and refollow
- **WHEN** a pessoa segue, repete seguir, deixa de seguir e segue novamente um perfil válido
- **THEN** cada ação SHALL retornar o estado atual e existir no máximo uma conexão

#### Scenario: Rejected or obsolete action
- **WHEN** uma requisição falha ou a conta muda durante o envio
- **THEN** a interface SHALL preservar o estado confirmado e não aplicar resultado de outra conta

### Requirement: Bloqueio de membros
O sistema SHALL permitir que um membro bloqueie e desbloqueie outro membro. Enquanto o bloqueio existir, nenhum dos dois SHALL conseguir seguir o outro, abrir conversa ou enviar mensagem ao outro, e o seguir existente nos dois sentidos SHALL ser desfeito no momento do bloqueio.

#### Scenario: Membro bloqueia outro
- **WHEN** um membro confirma o bloqueio de outro membro
- **THEN** o seguir entre os dois é desfeito nos dois sentidos, a conversa entre eles sai da caixa de entrada de quem bloqueou e nenhum dos dois consegue enviar mensagens

#### Scenario: Membro bloqueado tenta seguir ou enviar mensagem
- **WHEN** o membro bloqueado tenta seguir quem o bloqueou ou enviar mensagem
- **THEN** a ação é recusada com uma mensagem genérica de permissão, sem revelar o bloqueio

#### Scenario: Membro desbloqueia
- **WHEN** quem bloqueou desfaz o bloqueio
- **THEN** os dois voltam a poder se seguir, mas o seguir anterior não é restaurado automaticamente

### Requirement: Menu de ações da foto de perfil
O sistema SHALL mostrar, ao passar o mouse ou clicar na foto de perfil de outro membro, um menu com Seguir ou Deixar de seguir, Mensagem e Bloquear ou Desbloquear, nos posts do feed, nas listas da comunidade e de seguidores, no topo do perfil e no cabeçalho da conversa.

#### Scenario: Membro abre o menu de outro membro
- **WHEN** um membro autenticado passa o mouse ou clica na foto de outro membro
- **THEN** o menu mostra as três ações com o estado atual de seguir e de bloqueio

#### Scenario: Foto própria ou visitante
- **WHEN** a foto é da própria conta ou o visitante não está autenticado
- **THEN** o menu de ações não é exibido e a foto mantém o comportamento atual
