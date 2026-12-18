## Context

As fotos de posts e de perfil já usam `services/cloudinary_uploads.py` (envio assinado, recibo verificado, namespace por dono, bytes só em memória). Mensagens tem idempotência por chave de operação e preserva o rascunho em falhas.

## Decisions

- **Envio**: o app sobe a imagem ao Cloudinary quando o usuário clica em enviar (não ao escolher), reaproveitando a URL se o envio da mensagem falhar e for repetido com a mesma chave — mesmo padrão do banner.
- **Validação no Xano**: `image_url` opcional; se presente, precisa casar `https://res.cloudinary.com/<cloud>/image/upload/v…/codeboxd/messages/u{auth.id}/<32hex>.<ext>`. Texto pode ficar vazio quando há imagem; sem texto e sem imagem continua recusado. A idempotência compara texto **e** imagem.
- **Flag**: `CLOUDINARY_UPLOADS_ENABLED` (já ligada para posts). Com a flag desligada, o botão de anexar não aparece.
- **Privacidade**: URLs do Cloudinary são públicas porém não adivinháveis (UUID). Registrar como limitação; não há assinatura de entrega nesta versão.
- **Órfãos**: imagem enviada cuja mensagem nunca é confirmada fica no Cloudinary; aceita como limitação, sem limpeza automática nesta versão.

## Risks / Trade-offs

- Imagens não passam por moderação automática; a denúncia leva a imagem ao admin.
