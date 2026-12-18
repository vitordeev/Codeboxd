## ADDED Requirements

### Requirement: Documentos legais públicos
O sistema SHALL publicar Termos de Uso e Política de Privacidade acessíveis sem login, com versão e data, e SHALL ligá-los a partir do cadastro.

#### Scenario: Visitante abre a política
- **WHEN** um visitante acessa `/privacidade`
- **THEN** vê os dados coletados, os operadores, a retenção, o cookie essencial e o canal para exercer os direitos de titular

### Requirement: Headers de segurança no frontend
O frontend publicado SHALL enviar headers que impeçam sniffing de tipo, enquadramento por outros sites e downgrade de HTTPS.

#### Scenario: Resposta de qualquer página
- **WHEN** qualquer caminho do site publicado é requisitado
- **THEN** a resposta inclui `X-Content-Type-Options: nosniff`, proteção contra enquadramento, `Strict-Transport-Security` e `Referrer-Policy`
