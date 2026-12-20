## Por quê

A auditoria (tarefa 5.1 de `corrigir-achados-auditoria-seguranca`) mostrou que a função do Xano `Quick Start/enforce_role` não recusou um membro comum no teste publicado. Quatro rotas antigas do grupo `Titulos` dependem dela: POST, PUT, PATCH e DELETE em `titulos`. O app não usa esse grupo, mas as rotas estão expostas na API. Antes de divulgar o projeto no LinkedIn, o catálogo não pode ficar alterável por qualquer membro logado.

## O que muda

- Nas 4 rotas de escrita de `titulos`, trocar `Quick Start/enforce_role` pela mesma checagem explícita já usada no e-mail de boas-vindas: ler o registro `user` de `$auth.id` e exigir `role == "admin"` e `account_status == "active"`. Caso contrário, `accessdenied`.
- Publicar no Xano só esses 4 documentos, com backup, prévia e leitura de volta.
- Testar na API publicada: chamada sem login recebe 401, membro recebe 403 e nada é gravado.

Fora do escopo: remover o grupo `Titulos`, mexer no próprio `enforce_role` (depois desta change ele não protege mais nada) e as rotas GET, que são só de leitura.

## Capacidades

### Capacidades modificadas

- `admin-catalog-management`: as rotas antigas de escrita exigem administrador ativo.

## Impacto

`xano/api/titulos/titulos_POST.xs` e `xano/api/titulos/titulos/titulos_id_{PUT,PATCH,DELETE}.xs`, mais as versões publicadas no Xano. Nenhuma mudança no app.
