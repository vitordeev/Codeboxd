## ADDED Requirements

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
