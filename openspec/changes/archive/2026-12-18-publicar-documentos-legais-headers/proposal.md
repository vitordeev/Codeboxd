## Why

A auditoria de LGPD e segurança de 18/12/2026, aprovada pelo usuário, encontrou lacunas antes do lançamento de 19/12: não há Termos de Uso nem Política de Privacidade, o `netlify.toml` não define headers de segurança, faltam um plano de incidentes e um registro de rotação de chaves, e um script avulso (`test_xano.py`) imprime respostas da API.

## What Changes

- Páginas públicas `/termos` e `/privacidade`, com versão e data, linkadas no rodapé e no cadastro. Os textos são um modelo para revisão humana, não aconselhamento jurídico.
- Política com os dados coletados, as finalidades e bases legais, os operadores (Xano, Cloudinary, SendGrid, TMDB/DeepL, Netlify/Render), a retenção, o cookie essencial `codeboxd_auth` (sem analytics nem cookies não essenciais) e o canal para exclusão e exportação de dados.
- Headers no `netlify.toml`: `X-Content-Type-Options`, `X-Frame-Options`/`frame-ancestors`, `Referrer-Policy`, `Strict-Transport-Security`, `Permissions-Policy` (câmera liberada para o próprio site) e CSP em modo relatório.
- `docs/SEGURANCA.md` com o plano de resposta a incidentes, a rotação e revogação de chaves, a política para agentes de IA e o resultado do `pip-audit`.
- Remover `test_xano.py`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `controlled-shared-acceptance`: documentos legais públicos e headers de segurança no frontend publicado.

## Impact

`Codeboxd_main/pages/legal.py` (novo), registro de duas rotas em `Codeboxd_main/Codeboxd_main.py`, `netlify.toml`, `docs/SEGURANCA.md`, testes novos e remoção de `test_xano.py`. Sem mudança no Xano.
