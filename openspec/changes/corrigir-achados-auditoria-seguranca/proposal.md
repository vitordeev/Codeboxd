## Why

A auditoria de segurança de 18/12/2026 (`auditar-checklist-seguranca`, só leitura) marcou 5 itens como **CORRIGIR**. Em 18/12 o usuário aprovou corrigi-los:

1. **Chave vazada:** o commit `aed4810` de 28/09 trouxe `.env` e contas de teste, e o repositório é público.
2. **Rate limit:** o Xano não limita posts, comentários, denúncias, novas conversas nem cadastro, e os envios ao Cloudinary não têm limite por membro.
3. **Guards:** o evento `AdminState.stage_catalog_cover` grava arquivo no disco do backend sem conferir sessão nem papel.
4. **API sem login:** o endpoint `message/send_welcome_email`, sobra do modelo inicial do Xano, é público, dispara e-mail para qualquer `user_id` e permite descobrir quais ids existem.
5. **Cookie de sessão:** `codeboxd_auth` é publicado com `secure:false`. O frontend é compilado na Netlify, onde `COOKIE_SECURE` não estava definido.

## What Changes

- **Chave vazada.** Não há mudança de código. Verificação sanitizada:
  - o token TMDB do commit é diferente do atual e o TMDB o recusa com 401 (já rotacionado em `proteger-credenciais-expostas`, out/2026);
  - as contas 7 e 8 do arquivo vazado já estavam com `account_status=disabled`.
- **Limites no Xano**, por membro e por janela de 60 s, no padrão do limite de mensagens: posts 5, comentários 10, denúncias 5 e novas conversas 10. Cadastro: no máximo 20 contas novas por minuto no total.
- **Limite de envios ao Cloudinary** no backend Reflex: 20 imagens a cada 10 minutos por membro. Os arquivos recebidos passam a ser lidos até no máximo 5 MB + 1 byte, sem carregar o arquivo inteiro na memória.
- **`stage_catalog_cover`** passa a exigir sessão de admin antes de ler ou gravar o arquivo.
- **`message/send_welcome_email`** passa a exigir login e papel de admin. O app não usa esse endpoint.
- **Netlify:** `COOKIE_SECURE=true` no ambiente de build.

## Capabilities

### New Capabilities

### Modified Capabilities
- `operational-reliability`: limites contra abuso por membro.
- `admin-catalog-management`: a preparação de capa exige admin.
- `user-authentication`: cookie seguro em produção e nenhum envio de e-mail sem login.

## Impact

- **Xano** (publicado com backup, prévia e leitura de volta): `posts_POST`, `comments_POST`, `reports_POST`, `conversations_POST`, `auth/signup_POST` e `message/send_welcome_email_POST`.
- **App:** `services/cloudinary_uploads.py`, `state/admin.py`, `state/social.py`, `state/messages.py` e `netlify.toml`.
- **Fora do escopo** (itens RISCO da auditoria; ficam para uma change própria, com aprovação):
  - recuperação de senha: tentativas zeradas a cada código novo e resposta 404 que revela se o e-mail tem conta;
  - fila global do limitador do Reflex;
  - CSP em modo de bloqueio;
  - fotos de mensagens em URL pública;
  - exclusão de conta pelo próprio membro.
