## ADDED Requirements

### Requirement: Cookie de sessão seguro em produção
O frontend publicado MUST gravar o cookie de sessão com o atributo `Secure`.

#### Scenario: Bundle publicado
- **WHEN** o frontend é compilado na Netlify
- **THEN** as opções do cookie `codeboxd_auth` têm `secure` verdadeiro

### Requirement: Nenhum envio de e-mail sem login
O backend MUST recusar envios de e-mail transacional disparados por quem não está logado, exceto o código de recuperação de senha.

#### Scenario: Boas-vindas sem login
- **WHEN** um cliente anônimo chama o endpoint de boas-vindas
- **THEN** a chamada é recusada sem enviar e-mail nem revelar se o id existe
