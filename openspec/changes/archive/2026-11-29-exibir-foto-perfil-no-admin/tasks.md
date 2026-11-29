## 1. Carregar identidade no acesso ao painel

- [x] 1.1 Reutilizar o endpoint e o formato aninhado `profile.avatar_url` da pagina principal, preservando a URL como texto. Teste local cobre URL HTTP e valida o `user_id` retornado.
- [x] 1.2 Preservar atualizacao ao abrir o menu e fallback sem foto; testes administrativos e compilacao Reflex aprovados em 28/11/2026.

## 2. Verificacao visual

- [x] 2.1 Abrir o painel com a conta admin e confirmar visualmente a foto sem abrir o menu; confirmar fallback quando nao houver foto ou quando o perfil falhar. Aceite manual confirmado pelo usuario em 29/11/2026.

Diagnostico e resultados locais registrados em `validation/validation-2026-11-28-causa-raiz.md`. O usuario confirmou validacao e aprovacao da change em 29/11/2026; detalhes e limites do aceite estao em `validation/aceite-usuario-2026-11-29.md`.
