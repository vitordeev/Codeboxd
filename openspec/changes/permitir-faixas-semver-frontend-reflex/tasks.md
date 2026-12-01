# Tasks

## 1. Faixas de dependências

- [x] 1.1 Confirmar em `git diff -- reflex.lock/package.json` que as 13 dependências existentes apenas passaram de pins exatos para constraints `^`, sem inclusão ou remoção de pacotes; registrar a evidência em `validation/pre-publicacao-20261130.md`.
- [x] 1.2 Validar com o Python do `.venv` que o manifesto e as constraints de raiz de `package-lock.json` são JSON válido e correspondem nas 13 dependências; registrar o resultado no mesmo relatório.
- [ ] 1.3 Fazer instalação limpa e smoke test do build/frontend em ambiente isolado, registrando versões resolvidas e resultado; não presumir aprovação a partir da comparação estática.
