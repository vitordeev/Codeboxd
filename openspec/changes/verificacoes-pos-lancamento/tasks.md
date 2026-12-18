## 1. Mensagens (de `implementar-mensagens-privadas`)

- [ ] 1.1 Conversa com mais mensagens que uma página: ao carregar mensagens antigas, a posição de leitura é preservada (2.13).
- [ ] 1.2 Textos longos sem overflow, ordem de foco e rótulos de acessibilidade em 1440px e 390px (2.18).
- [ ] 1.3 Denúncia de mensagem chega à fila do admin com o trecho da conversa (3.2); exige login de admin.

## 2. Fotos e uploads (de `enviar-fotos-mensagens` e `trocar-upload-por-camera-galeria`)

- [ ] 2.1 Celular real: "Tirar foto" abre a câmera e "Galeria" abre a galeria, nas mensagens e nas demais telas.
- [ ] 2.2 Navegador: seletor da imagem do post, capas do admin (cadastro e edição) e todas as telas em 390px.

## 3. Bloqueio (de `bloquear-membros-menu-perfil`)

- [ ] 3.1 Fechar o diálogo de confirmação de bloqueio ao trocar de página (hoje continua aberto quando a ação falhou com 429).

## 4. Limite de requisições

- [ ] 4.1 Avaliar o limite de requisições do plano do Xano (429 frequentes em testes seguidos) e o impacto no uso real.
