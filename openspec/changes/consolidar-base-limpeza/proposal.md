## Why

A worktree principal ficou em `task/cloudinary-imagens-20261129` (`3240e10`), atrás de `origin/main` (`098ed9d`), com 360 entradas não commitadas. Parte já está no `main` em versão sanitizada, parte é duplicata de snapshots e parte é código funcional ainda não integrado. É preciso uma base limpa antes de distribuir novas tarefas entre Claude Code e Codex.

## What Changes

- Levar para uma branch nova sobre `origin/main` o código local ainda não integrado: mascote de login/cadastro, ações do editor de perfil e exibição de banner legado, com teste.
- Versionar os registros arquivados limpos dessas entregas (`2026-11-27-alinhar-mascotes-autenticacao` e `2026-11-27-espacamento-acoes-editar-perfil`).
- Arquivar as changes completas `corrigir-regressoes-validacao-local` (4/4) e `documentar-manual-uso-readme` (4/4). Manter ativa `preparar-homologacao-xano-admin` (4/8).
- Descartar da worktree antiga, com backup externo prévio, as duplicatas e as versões não sanitizadas já cobertas pelo `main`.

## Capabilities

### New Capabilities

### Modified Capabilities

## Impact

Código de autenticação e perfil (`login.py`, `account.py`, `social.py`, `state/social.py`, `codeboxd.css`, `assets/mascot-login.png`), um teste e documentação OpenSpec. Sem alteração em Xano, Cloudinary, dados reais ou deploy.
