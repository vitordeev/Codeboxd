## Por quê

Depois de publicar `ocultar-contas-desativadas-comunidade`, a comunidade ainda listava 4 perfis (13, 15, 59 e 60) cujo usuário não existe mais: sobrou só a linha na tabela `profile`. A rota filtra apenas usuários **desativados**; um usuário apagado não entra nessa lista, e por isso o perfil órfão continua aparecendo. O usuário pediu para tirar essas contas de teste da comunidade em 20/12/2026.

## O que muda

- `GET /profiles`, com ou sem busca, passa a devolver só perfis cujo usuário **existe e não está desativado**. A regra deixa de ser "excluir desativados" e passa a ser "incluir só os visíveis".
- `GET /profiles/{user_id}` não muda: já responde 404 quando o usuário não existe.

Fora do escopo: apagar as linhas órfãs da tabela `profile`. Isso não é necessário para escondê-las e não teria volta.

## Capacidades

### Capacidades modificadas

- `user-profile`: perfis sem usuário ativo ficam ocultos.

## Impacto

`xano/api/codeboxd/profiles_GET.xs`, publicada com backup, prévia e conferência; testes de contrato.
