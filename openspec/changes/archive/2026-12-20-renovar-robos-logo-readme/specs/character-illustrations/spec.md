## ADDED Requirements

### Requirement: Cena do robô por página
Cada página de acesso, a 404 e os estados vazios principais SHALL mostrar uma cena própria do robô, com a mesma anatomia e paleta, e uma pose ligada à função da tela.

#### Scenario: Estado vazio de mensagens
- **WHEN** um membro sem conversas abre as mensagens
- **THEN** vê o robô segurando uma carta, junto do texto e da ação, e a imagem é ignorada por leitores de tela
