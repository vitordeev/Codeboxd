## ADDED Requirements

### Requirement: Editor de perfil fecha após salvar
O sistema SHALL fechar o diálogo "Editar perfil" automaticamente quando o perfil for salvo com sucesso e SHALL mantê-lo aberto, com a mensagem de erro, quando o salvamento falhar.

#### Scenario: Salvamento bem-sucedido
- **WHEN** o dono do perfil clica em "Salvar perfil" e a API confirma a atualização
- **THEN** o diálogo fecha e a página exibe os dados atualizados do perfil

#### Scenario: Salvamento com erro
- **WHEN** o nome de usuário é inválido ou a API recusa a atualização
- **THEN** o diálogo permanece aberto exibindo a mensagem de erro
