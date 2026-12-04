## 1. Normalização documental

- [x] 1.1 Conferir checklists ativos e relacionar os próximos aceites em `openspec/PENDENCIAS.md`.
- [x] 1.2 Registrar diferenças locais, branches protegidas e decisões pendentes.
- [x] 1.3 Validar a change e as referências atualizadas.

## Inventário Git de 01/12/2026

- Worktree principal em `task/cloudinary-imagens-20261129` no commit `3240e10`. Há dez commits além da referência local de `origin/develop` e onze além de `origin/main`. Eles incluem reconciliação de imagens e contratos, correções de feed e de séries, teste de denúncias e documentação OpenSpec.
- Alterações locais funcionais incluem mascote no login/cadastro, ações do editor de perfil e tratamento de banner legado. Os registros correspondentes estão em `archive/2026-11-27-alinhar-mascotes-autenticacao`, `archive/2026-11-27-espacamento-acoes-editar-perfil` e na change ativa `corrigir-imagens-feed-banner-perfil`. O mascote tem um arquivo de imagem ainda fora do índice do Git.
- As worktrees de `main` e `temp/video-recording-20261121` contêm alterações locais e arquivos não rastreados. Revisar sobreposição de perfil, administração, Xano e deploy antes de integrar. As referências locais de `origin/main` e `origin/develop` têm o mesmo conteúdo.
- Proteger `main`, `develop` e a branch visual do colaborador. Enquanto seu nome exato estiver pendente, preservar também `task/ajustes-app-20261120`, `task/ui-foundations-20261111` e `task/ui-rails-acceptance-20261111`.
- As referências remotas de `task/admin-readiness-20261111`, `task/email-acceptance-20261111`, `task/homologacao-xano-20261111` e `task/performance-context-20261109` têm um commit exclusivo cada. Revisar as evidências e ferramentas correspondentes antes de decidir seu destino.
- Candidatas à limpeza por ancestralidade nas duas branches principais: `handoff/retomada-20261111`, `integration/salvar-develop-20261111`, `integration/sync-develop-20261110`, `task/admin-acceptance-9-2-20261105`, `task/cloudinary-limites-20261111`, `task/reconciliar-main-develop-20261129` e `wip/performance-preservada-20261111`. A classificação usa as referências do clone e depende de confirmação no remoto antes de qualquer remoção.

## Evidência local

`git status --short --branch`, `git branch -avv`, `git worktree list` e `git log origin/develop..HEAD` sustentam o inventário. `git diff --quiet origin/main origin/develop` retornou 0 e `git diff --check -- Codeboxd_main assets tests` passou. A rodada é documental. Os aceites de aplicação, API remota, navegador e publicação continuam nos checklists de origem.

`openspec validate --changes` aprovou 11 de 11 changes. Os dez links para checklists do inventário vigente foram conferidos no workspace e `git diff --check` passou para os dois documentos centrais atualizados.
