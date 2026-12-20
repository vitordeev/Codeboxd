## ADDED Requirements

### Requirement: Rotas legadas de títulos exigem administração ativa
O backend MUST recusar criação, edição e exclusão na tabela legada `titulos` para quem não for administrador com conta ativa, antes de qualquer gravação.

#### Scenario: Membro comum tenta apagar um título
- **WHEN** um membro logado chama DELETE em `titulos/{id}`
- **THEN** a resposta é 403 e nenhum registro é alterado

#### Scenario: Visitante sem login
- **WHEN** um cliente sem sessão chama uma rota de escrita de `titulos`
- **THEN** a resposta é 401
