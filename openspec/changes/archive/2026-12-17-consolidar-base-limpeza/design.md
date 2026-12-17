## Context

O inventário de 17/12/2026 comparou cada arquivo local com `origin/main`: 45 idênticos, 270 ausentes, 16 diferentes e 20 apagados localmente que seguem ativos no `main`. As diferenças em changes ativas são do texto anterior à sanitização do PR #45. Os snapshots `archive/2026-11-30-*` são cópias idênticas das changes reativadas e 26 arquivos contêm dados que o `main` sanitizou.

## Decisions

- Base: branch `task/limpeza-base-20261217` sobre `origin/main`, numa worktree separada em `.local/worktrees/`, para não mexer na worktree principal antes da validação.
- Código: aplicar o diff local por `git apply --3way`. O único conflito, em `login.py`, junta o mascote novo com a classe `codeboxd-login-story` do `main`.
- Snapshots duplicados e textos não sanitizados não entram no Git. Ficam no backup externo `C:\Users\victo\Codeboxd-backups\limpeza-20261217\` e na ref local `refs/backup/limpeza-20261217`.
- Changes completas são arquivadas com `openspec archive`. A que tem tarefas abertas continua ativa.
- A change `corrigir-imagens-feed-banner-perfil` continua ativa: o aceite visual do banner segue pausado.

## Risks / Trade-offs

- A validação é local (compile e testes unitários), sem navegador nem API remota. O aceite visual segue nas changes de origem.
