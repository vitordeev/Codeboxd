## Why

Em 18/12/2026 o colaborador do usuário testou o deploy (Netlify + Render) e relatou quatro problemas:
1. foto de perfil e banner não eram salvos;
2. parecia ser preciso que as duas contas estivessem online para trocar mensagens;
3. imagens das publicações do feed falhavam como as do perfil;
4. a busca por "Doomsday" não trazia *Avengers: Doomsday* como resultado principal.

A investigação no site publicado mostrou:
- **Itens 1 e 3, mesma origem.** No Render, o Cloudinary recusa o envio ("O serviço de imagens não aceitou o envio"). As credenciais do `.env` local respondem 200 no ping da API do Cloudinary e o código é o mesmo, então as variáveis do Cloudinary no Render estão diferentes. Além disso, o editor de perfil exigia clicar em "Preparar foto" ou "Preparar banner" antes de "Salvar perfil"; quem escolhia a foto e salvava direto perdia a imagem sem aviso.
- **Item 2.** A mensagem fica salva e o destinatário lê depois, mesmo offline. O bloqueio real era a regra de 17/12, que só deixava conversar quem se segue mutuamente, mais o aviso "as duas contas devem estar ativas", que parece "online". O usuário decidiu em 18/12 que qualquer membro pode conversar com qualquer outro, exceto com bloqueio ou conta desativada.
- **Item 4.** A ordenação usava só o casamento com o título: títulos idênticos e obscuros ("Doomsday" de 1928) ganhavam de "Avengers: Doomsday", e a popularidade informada pelas fontes era ignorada.

## What Changes

- **Mensagens:** a elegibilidade deixa de exigir seguir mútuo. Continua recusando conversa consigo mesmo, conta desativada e bloqueio em qualquer sentido, este com motivo genérico (`unavailable`). Os avisos do app não falam mais em "contas ativas" nem em seguir.
- **Perfil:** escolher a foto ou o banner já prepara a imagem; os botões "Preparar" saem. O envio ao Cloudinary continua acontecendo ao salvar.
- **Uploads:** quando o Cloudinary recusa, o backend registra no log o status e a mensagem do provedor, sem credenciais, sem assinatura e sem o texto assinado. A correção das variáveis no Render é feita pelo usuário.
- **Busca:** cada fonte informa a popularidade da obra (TMDB: popularidade + votos/100; Kitsu: usuários/100; Open Library: edições × 2). A ordenação soma o casamento com o título e log10(1 + popularidade). Títulos que não contêm o termo continuam fora.

## Capabilities

### New Capabilities

### Modified Capabilities
- `private-messaging`: elegibilidade sem seguir mútuo.
- `media-discovery`: relevância com popularidade.
- `user-profile`: foto e banner preparados ao escolher.

## Impact

- Xano: `Messages/eligibility`, `POST /conversations` e `POST /conversations/{id}/messages`, publicados com backup.
- App: `state/messages.py`, `pages/social.py`, `services/cloudinary_uploads.py`, `services/catalog.py` e testes.
- Render: o usuário confere `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY` e `CLOUDINARY_API_SECRET`.
- Listas e adição de obras às listas não mudam.
