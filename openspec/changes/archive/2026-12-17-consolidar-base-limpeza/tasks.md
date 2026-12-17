## 1. Consolidação

- [x] 1.1 Salvar backup externo de todos os arquivos não commitados e criar a ref local de backup.
- [x] 1.2 Criar a branch sobre `origin/main`, aplicar o código e os registros arquivados limpos e resolver conflitos.
- [x] 1.3 Rodar `reflex compile`, a suíte de testes na `.venv` e `git diff --check`; registrar os resultados.
- [x] 1.4 Arquivar `corrigir-regressoes-validacao-local` e `documentar-manual-uso-readme`; manter `preparar-homologacao-xano-admin` ativa.
- [x] 1.5 Validar com `openspec validate` e commitar localmente. `openspec validate consolidar-base-limpeza --type change` e `--specs` (34/34) aprovados. A alteração do `reflex.lock/package.json` gerada pelo compile ficou fora do commit.
- [x] 1.6 Limpar a worktree antiga das duplicatas e versões não sanitizadas, conferindo o backup antes.

## Evidência local de 17/12/2026

- Backup: `C:\Users\victo\Codeboxd-backups\limpeza-20261217\` com 331 arquivos no tar, o patch dos arquivos rastreados e o `status.txt`. A ref local `refs/backup/limpeza-20261217` aponta para o stash-commit `3cb2cf1`.
- Branch `task/limpeza-base-20261217` sobre `origin/main` `098ed9d`, em `.local/worktrees/limpeza-base-20261217`. `git apply --3way` funcionou de forma limpa em 5 de 6 arquivos. O conflito em `login.py` foi resolvido mantendo `auth_mascot(login=True)` e a classe `codeboxd-login-story` do `main`.
- `reflex compile --dry` (Reflex 0.9.11.post1, `.venv`, sem `.env` na worktree): sucesso.
- `python -m unittest discover -s tests`: 817 executados e 6 falhas. As mesmas 6 falhas aparecem num checkout limpo de `origin/main` `098ed9d`: 5 em `test_discovery` e 1 em `test_home_background`, da busca local do PR #46. Não fazem parte do escopo desta change e ficam registradas em `PENDENCIAS.md`. Os demais 811 passaram, incluindo o novo teste de banner.
- `git diff --check`: aprovado.
- `openspec archive` gerou `archive/2026-12-17-corrigir-regressoes-validacao-local`, com o requisito "Series first-page recovery" acrescentado a `specs/media-discovery`, e `archive/2026-12-17-documentar-manual-uso-readme`. Essa versão acrescenta a tarefa do `.gitignore` à cópia de `2026-11-29`.
- Sem navegador, API remota ou deploy nesta rodada.
- Limpeza da worktree principal: o backup foi conferido antes (331/331 arquivos idênticos por `cmp`, ref `refs/backup/limpeza-20261217` presente, `git apply --check -R` do patch aprovado). Depois: `git restore` dos arquivos rastreados e remoção dos 321 arquivos não rastreados listados no backup. Status vazio. A worktree principal passou para `task/limpeza-base-20261217` (`5ff7e2f`), sem upstream, para evitar push acidental para `main`. A worktree temporária foi removida.
- Descartados, com cópia apenas no backup: snapshots duplicados `archive/2026-11-30-*` (oito changes reativadas e três arquivadas localmente), a cópia `archive/2026-11-27-corrigir-imagens-feed-banner-perfil` e as versões não sanitizadas de changes ativas, já cobertas pelo `main`.
- Push autorizado em 17/12/2026: `origin/task/limpeza-base-20261217` em `27e1930`, conferido com `git ls-remote`. A triagem do diff contra `origin/main` não encontrou padrões sensíveis. O PR não foi aberto pelo agente porque o GitHub CLI não está instalado; a descrição foi entregue ao usuário.
- Integração: PR #47 incorporado em `origin/main` `6cd7b2d`, conferido por `git fetch` e `git merge-base --is-ancestor`. Arquivada em 17/12/2026 com `openspec archive` (sem specs, `skip_specs: true`).
