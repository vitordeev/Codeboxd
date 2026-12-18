# Instalação limpa e smoke test do frontend — 18/12/2026

## Ambiente

- Worktree nova em `origin/main` `a2e1843`, sem `.web` anterior; Python do `.venv` do projeto; Reflex 0.9.11.post1; bun gerenciado pelo Reflex.
- Comando: `reflex export --frontend-only --no-zip` com `API_URL=http://localhost:8000` (só para o build). Saída 0 em 77 s; `.web` inicializado do zero e dependências instaladas pelo Reflex.

## Versões resolvidas (`.web/node_modules`)

react 19.2.8, react-dom 19.2.8, vite 8.2.2, lucide-react 1.26.0, react-router 8.3.1, @radix-ui/themes 3.3.0, tailwindcss 4.3.0 — iguais aos pins do manifesto.

## Smoke test do build

- `.web/build/client` com 54 entradas, incluindo `404.html` (fallback SPA usado pelo `netlify.toml`).
- Servidor estático local: `/`, `/feed.html`, `/404.html` e `/admin.html` responderam 200; os 32 assets JS/CSS referenciados por `index.html` responderam 200, nenhum falho.

## Achado sobre as faixas `^`

- Na main, `reflex.lock/package.json` já tem versões exatas: o commit `74347c3` (busca local) desfez as faixas `^` de `f78f49b`.
- O próprio Reflex regenera esse manifesto a cada `init`/`run`/`export`: após a instalação limpa, o arquivo diferia da main só em fim de linha (`git diff --ignore-cr-at-eol` vazio), com as versões exatas definidas pelo Reflex.
- Logo, faixas `^` editadas à mão não sobrevivem à próxima execução. `reflex.lock/package-lock.json` ainda registra `^` na raiz, mas o Reflex 0.9 instala com bun (`bun.lock`); esse arquivo não participa da instalação.

## Limites

Build e servidor estático apenas; sem backend nem navegador. A validação das jornadas no host fica em `preparar-deploy-netlify` 3.2.
