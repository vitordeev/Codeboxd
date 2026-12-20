## ADDED Requirements

### Requirement: Remoção de conteúdo denunciado disponível no ambiente publicado
O backend publicado MUST oferecer a remoção do alvo de uma denúncia pendente somente para administrador ativo, removendo o alvo e resolvendo a denúncia na mesma transação.

#### Scenario: Admin remove um post denunciado
- **WHEN** um admin ativo pede a remoção do alvo de uma denúncia pendente de post
- **THEN** o post, seus comentários e curtidas são removidos, a imagem entra na fila de limpeza e a denúncia fica resolvida

#### Scenario: Membro comum tenta remover
- **WHEN** um membro comum chama a remoção
- **THEN** a resposta é 403 e nada muda
