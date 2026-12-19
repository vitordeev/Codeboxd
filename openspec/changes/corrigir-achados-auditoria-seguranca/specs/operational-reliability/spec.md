## ADDED Requirements

### Requirement: Limites contra abuso por membro
O sistema SHALL limitar, por membro e por janela de 60 segundos, a criação de publicações (5), comentários (10), denúncias (5) e novas conversas (10), SHALL limitar o cadastro a 20 contas novas por minuto no total e SHALL limitar os envios de imagem ao provedor a 20 a cada 10 minutos por membro, respondendo com uma mensagem que explique a espera.

#### Scenario: Excesso de publicações
- **WHEN** um membro tenta criar a 6ª publicação em menos de 60 segundos
- **THEN** a publicação é recusada com um aviso para esperar, e as anteriores continuam salvas

#### Scenario: Arquivo enorme
- **WHEN** alguém envia um arquivo bem maior que 5 MB
- **THEN** o backend lê no máximo 5 MB + 1 byte e recusa o arquivo sem carregá-lo inteiro na memória
