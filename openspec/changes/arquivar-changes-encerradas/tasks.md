## 1. Arquivamento

- [x] 1.1 Arquivar `atualizar-relatorio-agente`, `normalizar-base-projeto` e `reativar-pendencias-release`.
- [x] 1.2 Arquivar `preparar-homologacao-xano-admin` como substituída, sem marcar as caixas abertas.
- [x] 1.3 Atualizar `PENDENCIAS.md`, corrigir links para os caminhos arquivados e validar com `openspec validate` e `git diff --check`.

## Evidência local de 17/12/2026

- Worktree `.local/worktrees/fase0-arrumacao-20261217`, branch `docs/fase0-arquivar-changes`, sobre `origin/main` `04c5595`.
- `openspec archive --yes` gerou `archive/2026-12-17-atualizar-relatorio-agente`, `archive/2026-12-17-normalizar-base-projeto`, `archive/2026-12-17-reativar-pendencias-release` e `archive/2026-12-17-preparar-homologacao-xano-admin`.
- No arquivamento de `preparar-homologacao-xano-admin`, o CLI criou a spec `openspec/specs/isolated-acceptance-environment` com 3 requisitos não entregues. Ela foi removida antes do commit. O delta continua guardado na change arquivada.
- Links atualizados para os caminhos arquivados em `openspec/README.md`, `openspec/PENDENCIAS.md` e `openspec/planning/analise-consolidada-chat-2026-11-11.md`. Uma checagem em Python confirmou todos os links relativos desses arquivos, exceto 3 que já estavam quebrados antes, em `analise-consolidada-chat-2026-11-11.md`, e não fazem parte do escopo.
