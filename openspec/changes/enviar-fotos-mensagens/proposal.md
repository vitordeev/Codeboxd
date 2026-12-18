## Why

Em 18/12/2026, ao testar Mensagens, o usuário pediu que seja possível mandar foto na conversa, como nos apps de conversa. Hoje a mensagem aceita só texto.

## What Changes

- Anexar **uma imagem por mensagem** (PNG, JPG, WEBP ou GIF, até 5 MB), com legenda opcional; mensagem só com imagem passa a ser válida.
- A imagem vai para o Cloudinary em `codeboxd/messages/u{remetente}/{uuid}` e a mensagem guarda URL e metadados; o Xano aceita apenas URL Cloudinary do namespace do próprio remetente.
- Conversa mostra a imagem no balão (clicar abre em tamanho real); caixa de entrada mostra "📷 Foto" quando a última mensagem é só imagem.
- Denúncia de mensagem inclui a imagem no snapshot.
- Liga pela flag existente `CLOUDINARY_UPLOADS_ENABLED`, a mesma das fotos de posts (já ativa), sem configuração nova.

## Capabilities

### New Capabilities

### Modified Capabilities
- `external-post-images`: novo namespace de imagens de mensagens no mesmo provedor.

## Impact

- Xano: colunas de imagem em `private_message`; rota de envio aceita imagem; histórico, caixa de entrada e denúncia devolvem a imagem.
- Reflex: serviço de upload, estado do anexo no compositor, exibição no balão.
- Depende de `implementar-mensagens-privadas` e de `bloquear-membros-menu-perfil` (mesmos arquivos de mensagens); implementar depois que o bloqueio for concluído.
