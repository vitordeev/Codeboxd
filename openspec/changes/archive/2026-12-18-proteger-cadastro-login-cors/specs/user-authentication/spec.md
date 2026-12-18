## ADDED Requirements

### Requirement: Aceite dos documentos legais no cadastro
O sistema SHALL exigir aceite explícito, não pré-marcado, dos Termos de Uso e da Política de Privacidade para criar conta, e SHALL registrar a versão aceita e a data/hora.

#### Scenario: Cadastro sem aceite
- **WHEN** o visitante tenta criar conta sem marcar o aceite
- **THEN** a conta não é criada e o formulário indica o campo obrigatório

### Requirement: Limite de tentativas de login
O sistema SHALL bloquear temporariamente o login de uma conta após falhas consecutivas, sem revelar se o e-mail existe.

#### Scenario: Cinco senhas erradas seguidas
- **WHEN** alguém erra a senha de uma conta 5 vezes seguidas
- **THEN** novas tentativas nos próximos 15 minutos são recusadas com a mesma mensagem genérica, mesmo com a senha correta
