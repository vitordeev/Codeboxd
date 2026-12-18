## 1. Implementação (após `bloquear-membros-menu-perfil`)

- [ ] 1.1 Xano: colunas de imagem em `private_message`; envio com `image_url` validada pelo namespace do remetente; texto opcional com imagem; idempotência por texto e imagem; histórico, caixa de entrada e denúncia com a imagem.
- [ ] 1.2 Reflex: upload `codeboxd/messages/u{id}` pela flag `CLOUDINARY_UPLOADS_ENABLED`; anexo no compositor com prévia e remoção; reaproveitar URL em nova tentativa; imagem no balão e "📷 Foto" na caixa de entrada.
- [ ] 1.3 Testes de contrato e de estado; suíte completa.

## 2. Publicação e aceite

- [ ] 2.1 Publicar no Xano com backup e prévia; leitura de volta.
- [ ] 2.2 Navegador com duas contas: enviar foto com e sem legenda, recarregar, denunciar; 1440px e 390px.
