## 1. Implementação (Codex)

- [x] 1.1 Criar `/termos` e `/privacidade` em `pages/legal.py` com `LEGAL_VERSION`, registrar as rotas e ligá-las no rodapé. 18/12/2026: `pages/legal.py` com `LEGAL_VERSION = '2026-12-18'` (igual a `TERMS_VERSION`), data visível, aviso "Modelo sujeito a revisão." e placeholders `[E-MAIL DE CONTATO]` e `[NOME DO ENCARREGADO]`; páginas usam o `shell` de `pages/social.py`, sem CSS novo. Rotas registradas em `Codeboxd_main.py` com títulos; rodapé do `shell` ganhou "Termos de Uso" e "Privacidade". O cadastro já liga as duas rotas (change `proteger-cadastro-login-cors`).
- [x] 1.2 Adicionar os headers ao `netlify.toml` e um teste que os confira. 18/12/2026: `[[headers]] for = "/*"` com nosniff, `X-Frame-Options: DENY`, Referrer-Policy, HSTS, `Permissions-Policy: camera=(self), microphone=(), geolocation=()` e CSP em `Content-Security-Policy-Report-Only`; `[build]` e `[[redirects]]` intactos. `tests/test_netlify_headers.py` (tomllib) confere headers e build/redirects.
- [x] 1.3 Criar `docs/SEGURANCA.md` (incidentes, rotação de chaves, agentes de IA, `pip-audit`) e remover `test_xano.py`. 18/12/2026: documento criado só com nomes de variáveis (lidos de `.env.example` e do código; `.env` não foi aberto). `pip-audit 2.10.1` instalado no `.venv`; `python -m pip_audit -r requirements.txt` → "No known vulnerabilities found". Achados da auditoria separados em corrigidos e pós-entrega. `test_xano.py` removido.
- [x] 1.4 Suíte completa isolada e compilação. 18/12/2026: `tests/test_legal_pages.py` (rotas, versão, seções, render das duas páginas, rodapé, remoção do script) e `tests/test_netlify_headers.py`: 9 testes OK. Suíte completa com integrações desligadas (`python -m unittest discover -s tests`): 988 testes OK. As duas páginas foram renderizadas em Python (`terms_page().render()`, `privacy_page().render()`). Limitação: `reflex compile` não foi executado nesta rodada (memória da máquina; compilação feita por outro agente).

## 2. Aceite

- [ ] 2.1 Revisão humana dos textos legais pelo usuário.
- [ ] 2.2 Headers conferidos na URL publicada do Netlify.
