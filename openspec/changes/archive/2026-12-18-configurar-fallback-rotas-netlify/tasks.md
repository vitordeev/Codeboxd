## 1. Configuração

- [x] 1.1 Acrescentar a reescrita `/*` → `/404.html` (status 200, sem `force`) ao `netlify.toml`. Feito em 17/12/2026, com comentário explicando a prioridade dos arquivos estáticos.
- [x] 1.2 Adicionar teste que lê o `netlify.toml` e confirma regra, destino, status e ausência de `force`; conferir que a exportação local gera `404.html`. `tests/test_netlify_spa_fallback.py` (2 testes). A exportação de produção local de 17/12 contém `.web/build/client/404.html` e `__spa-fallback.html`; `reflex/utils/build.py` (Reflex 0.9.11.post1, linhas 278–283) copia o fallback para `404.html`.

## 2. Validação

- [x] 2.1 Rodar o teste novo, `openspec validate configurar-fallback-rotas-netlify --type change` e `git diff --check`. `python -m unittest tests.test_netlify_spa_fallback -v`: 2 testes OK; validate: válido; `git diff --check`: sem erros. A confirmação no site publicado continua em `preparar-deploy-netlify` 3.2.
