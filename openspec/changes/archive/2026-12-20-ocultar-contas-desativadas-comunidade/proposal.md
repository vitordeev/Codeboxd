## Por quê

Ao preparar o vídeo de demonstração em 20/12/2026, apareceram na lista pública "Pessoas da comunidade" 11 contas já desativadas: 7, 8, 9, 12 e 43 a 49, todas com nomes de teste. A rota `GET /profiles` lê a tabela `profile`, que não guarda o status da conta, e por isso lista também quem foi desativado. O perfil individual (`GET /profiles/{user_id}`) também continua acessível. Uma conta desativada por moderação ou limpeza não deve continuar visível para o público.

## O que muda

- `GET /profiles`, com ou sem busca, deixa de devolver perfis cujo usuário está com `account_status = "disabled"`.
- `GET /profiles/{user_id}` responde "Perfil não encontrado." (404) quando a conta está desativada.
- Ao reativar a conta, o perfil volta a aparecer, sem perda de dados.

Fora do escopo: publicações e comentários de contas desativadas, que a moderação já remove por denúncia, e as rotas de admin.

## Capacidades

### Capacidades modificadas

- `user-profile`: perfis de contas desativadas ficam ocultos do público.

## Impacto

`xano/api/codeboxd/profiles_GET.xs` e `profiles_user_id_GET.xs`, publicadas no Xano com backup, prévia e conferência. Testes de contrato em `tests/`.
