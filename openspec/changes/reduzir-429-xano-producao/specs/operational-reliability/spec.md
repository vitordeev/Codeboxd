## ADDED Requirements

### Requirement: Respeitar o limite de requisições do provedor de dados
O backend SHALL limitar o ritmo de pedidos ao provedor de dados a um número configurável por janela de 20 segundos e SHALL reaproveitar a última leitura da mesma sessão quando uma leitura em cache for recusada por limite.

#### Scenario: Rajada de navegação
- **WHEN** uma página dispara mais pedidos do que a janela permite
- **THEN** os pedidos excedentes esperam a vaga, por tempo limitado, em vez de serem enviados e recusados pelo provedor

#### Scenario: Provedor recusa por limite
- **WHEN** o provedor responde 429 com `Retry-After`
- **THEN** as telas com leitura recente da mesma sessão (até 5 minutos) continuam mostrando esses dados em vez de erro

#### Scenario: Limite desligado
- **WHEN** `XANO_RATE_LIMIT_PER_20S` é `0`
- **THEN** os pedidos não passam pelo limitador
