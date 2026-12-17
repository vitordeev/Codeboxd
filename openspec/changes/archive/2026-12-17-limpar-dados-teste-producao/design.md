## Context

Inventário de 17/12/2026 pela Metadata API (usernames e status, sem e-mails). O usuário deu autonomia total ao agente para o fechamento do projeto.

## Decisions

- Suspender em vez de apagar: segue a política do painel, mantém a integridade referencial de follows, posts e interações, e é reversível.
- A classificação usa os prefixos dos scripts de teste do repositório (`cbtest_`, `visual_`, `auth_` e `cbshared_`). Contas sem esses prefixos não são alteradas.
- As personas `cbvideo20261121_*` ficam ativas como conteúdo de demonstração da gravação de 21/11. A decisão pode ser revista antes da publicação.
- A obra 278 ("homi arania") é mantida porque é o critério de aceite de `incluir-obras-manuais-na-busca` 3.3.
- Backup de linhas e status em `C:\Users\victo\Codeboxd-backups\limpeza-dados-teste-20261217\backup.json`, fora do repositório.

## Risks / Trade-offs

- Contas suspensas continuam no banco. Isso é aceitável, já que não aparecem como ativas.
