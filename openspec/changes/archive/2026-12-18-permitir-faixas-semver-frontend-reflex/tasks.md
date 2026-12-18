# Tasks

## 1. Faixas de dependências

- [x] 1.1 Confirmar em `git diff -- reflex.lock/package.json` que as 13 dependências existentes apenas passaram de pins exatos para constraints `^`, sem inclusão ou remoção de pacotes; registrar a evidência em `validation/pre-publicacao-20261130.md`.
- [x] 1.2 Validar com o Python do `.venv` que o manifesto e as constraints de raiz de `package-lock.json` são JSON válido e correspondem nas 13 dependências; registrar o resultado no mesmo relatório.
- [x] 1.3 Fazer instalação limpa e smoke test do build/frontend em ambiente isolado, registrando versões resolvidas e resultado; não presumir aprovação a partir da comparação estática. 18/12/2026: instalação limpa e export aprovados com as versões exatas geradas pelo Reflex; páginas e 32 assets com 200. As faixas `^` não se mantêm porque o Reflex regenera o manifesto; aplicado o rollback para pins exatos previsto no design. [Evidência](validation/instalacao-limpa-20261218.md).
