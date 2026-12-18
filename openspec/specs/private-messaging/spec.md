# private-messaging Specification

## Purpose
TBD - created by archiving change implementar-mensagens-privadas. Update Purpose after archive.

## Requirements

### Requirement: Conversas individuais privadas
O sistema MUST oferecer caixa de entrada e histórico de conversas individuais. Cada par de membros MUST ter no máximo uma conversa. Cada leitura ou escrita MUST validar a sessão, a participação e as permissões da conta.

#### Scenario: Participantes retomam uma conversa
- **WHEN** dois membros autorizados trocam mensagens de texto e reabrem a conversa
- **THEN** a mesma conversa e seu histórico paginado estão disponíveis sem lacunas ou duplicatas

#### Scenario: Terceiro tenta acessar a conversa
- **WHEN** uma conta não participante solicita a conversa ou tenta enviar uma mensagem usando seu identificador
- **THEN** o acesso é rejeitado sem revelar conteúdo ou registrar mensagem

### Requirement: Envio de texto com nova tentativa segura
O sistema MUST validar o texto no servidor, preservar o rascunho em caso de falha de envio e identificar novas tentativas da mesma operação.

#### Scenario: Confirmação do envio se perde
- **WHEN** o cliente repete o envio com a mesma chave e conteúdo após perder a confirmação
- **THEN** o servidor retorna a mensagem já registrada sem criar duplicata

### Requirement: Denúncia de mensagem privada
O sistema MUST permitir que um participante denuncie uma mensagem acessível. O contexto MUST vir do registro persistido e ficar disponível somente para a análise autorizada.

#### Scenario: Participante denuncia uma mensagem
- **WHEN** um participante envia uma denúncia válida
- **THEN** a fila recebe o contexto mínimo da mensagem sem disponibilizar a conversa na área pública

### Requirement: Elegibilidade para conversar
O sistema MUST permitir iniciar conversa e enviar mensagens somente entre dois membros ativos que se seguem mutuamente, e MUST recusar conversa consigo mesmo. Se a condição deixar de valer, o histórico MUST continuar legível pelos participantes ativos, mas novos envios MUST ser recusados.

#### Scenario: Seguir mútuo desfeito
- **WHEN** um dos participantes deixa de seguir o outro e alguém tenta enviar uma mensagem
- **THEN** o envio é recusado e o histórico continua disponível para os dois

#### Scenario: Participante desativado
- **WHEN** a conta de um participante é desativada
- **THEN** ela não lê nem envia, e o outro participante vê o histórico com o participante marcado como desativado, sem poder enviar

### Requirement: Limites de texto e de frequência
O sistema MUST aceitar mensagens de 1 a 2.000 caracteres após remover os espaços das pontas, preservando as quebras de linha, e MUST limitar cada remetente a 20 envios por minuto.

#### Scenario: Limite de frequência excedido
- **WHEN** um remetente tenta o 21º envio dentro de um minuto
- **THEN** o servidor responde 429 com o tempo de espera e o cliente preserva o rascunho
