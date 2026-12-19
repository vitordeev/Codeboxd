## MODIFIED Requirements

### Requirement: Elegibilidade para conversar
O sistema MUST permitir iniciar conversa e enviar mensagens entre quaisquer dois membros ativos, sem exigir que se sigam, e MUST recusar conversa consigo mesmo, com conta desativada ou quando houver bloqueio em qualquer sentido, sem revelar o bloqueio a quem foi bloqueado. O destinatário não precisa estar conectado: a mensagem fica salva e aparece quando ele entrar. Se a condição deixar de valer, o histórico MUST continuar legível pelos participantes ativos, mas novos envios MUST ser recusados.

#### Scenario: Membros que não se seguem
- **WHEN** um membro abre conversa com outro membro ativo que ele não segue e envia uma mensagem
- **THEN** a conversa é criada, a mensagem é salva e o destinatário a vê quando entrar, mesmo que estivesse desconectado no envio

#### Scenario: Seguir mútuo desfeito
- **WHEN** um dos participantes deixa de seguir o outro e alguém tenta enviar uma mensagem
- **THEN** o envio continua permitido, porque seguir não é mais condição para conversar (desde 18/12/2026)

#### Scenario: Bloqueio
- **WHEN** um dos dois bloqueou o outro e alguém tenta enviar
- **THEN** o envio é recusado com um motivo genérico, e o histórico continua disponível

#### Scenario: Participante desativado
- **WHEN** a conta de um participante é desativada
- **THEN** ela não lê nem envia, e o outro participante vê o histórico com o participante marcado como desativado, sem poder enviar
