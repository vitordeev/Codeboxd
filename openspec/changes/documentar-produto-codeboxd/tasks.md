## 1. Preparação

- [x] 1.1 Worktree `.local/worktrees/docs-produto-20261218`, branch `docs/documentos-produto-20261218` a partir de `origin/main` (`26ccb41`), sem upstream.
- [x] 1.2 Ler `AGENTS.md`, `openspec/README.md`, `openspec/PENDENCIAS.md`, configs de deploy e as changes ativas e arquivadas de dez/2026.

## 2. Documentos

- [x] 2.1 `docs/produto/README.md` (índice).
- [x] 2.2 `docs/produto/PRD.md`.
- [x] 2.3 `docs/produto/TRD.md`.
- [x] 2.4 `docs/produto/FLUXO_DO_USUARIO.md`.
- [x] 2.5 `docs/produto/ESQUEMA_BANCO.md`.
- [x] 2.6 `docs/produto/PLANO.md`.
- [x] 2.7 `docs/produto/REGRAS_IA.md`.

## 3. Verificação

- [x] 3.1 Conferir cada documento contra as fontes citadas no rodapé. Conferência estática (leitura de código, `.xs`, specs e changes); nenhum teste executado, Xano e APIs externas não consultados. Correções feitas na conferência: biblioteca sem filtro por status, comunidade sem campo de busca, remoção de alvo de denúncia restrita a publicação, comentário, resenha e obra.
- [x] 3.2 Varredura de segredos no diff com a lista de padrões combinada com o coordenador (domínio e identificadores do workspace Xano, tokens, senhas, e-mails pessoais) e `python tools/check_staged_secrets.py`.
- [x] 3.3 `openspec validate documentar-produto-codeboxd --type change`.
- [x] 3.4 Um commit local, sem push (branch sem upstream).

## Evidências

- Mapa de endpoints por tabela: leitura das operações `db.*`, `auth` e `function.run` de todos os `xano/api/**/*.xs` e `xano/function/**/*.xs` (81 + 13 arquivos).
- Divergências registradas em `docs/produto/PRD.md` e `docs/produto/TRD.md` (seções finais); nada corrigido nesta change.
- Varredura do diff: nenhuma ocorrência dos padrões; `tools/check_staged_secrets.py` com `passed: true` e nenhum achado.
- `openspec validate documentar-produto-codeboxd --type change`: válido.
