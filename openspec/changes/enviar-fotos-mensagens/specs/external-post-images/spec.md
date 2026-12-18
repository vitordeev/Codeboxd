## ADDED Requirements

### Requirement: Fotos em mensagens privadas
O sistema SHALL permitir anexar uma imagem por mensagem privada, hospedada no provedor externo de imagens no namespace do remetente, e SHALL recusar no servidor qualquer URL de imagem fora desse namespace.

#### Scenario: Participante envia uma foto
- **WHEN** um participante anexa uma imagem válida de até 5 MB, com ou sem legenda, e envia
- **THEN** a imagem é hospedada externamente, a mensagem guarda sua URL e os dois participantes veem a foto no histórico após recarregar

#### Scenario: URL de imagem de outro dono
- **WHEN** o envio traz uma URL de imagem que não pertence ao namespace do remetente
- **THEN** o servidor recusa a mensagem e nada é gravado

#### Scenario: Envio repetido após falha
- **WHEN** o envio da mensagem falha depois do upload e o participante tenta de novo
- **THEN** a mesma imagem é reaproveitada, sem novo upload e sem mensagem duplicada
