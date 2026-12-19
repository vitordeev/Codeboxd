# Investigação e validação — 18/12/2026

Site publicado (`codeboxds.netlify.app` + `codeboxd-backend.onrender.com`), Chrome headless e contas de teste `@example.com`. Sem tokens, segredos ou dados de membros reais.

## Itens 1 e 3: imagens

- **Escolher a foto e clicar direto em "Salvar perfil"**, nos dois seletores: nenhuma requisição `/_upload`, nenhuma mensagem, e a imagem foi descartada. O editor exigia "Preparar foto" ou "Preparar banner".
- **Com "Preparar":**
  - `POST /_upload` no Render respondeu 200 duas vezes;
  - ao salvar, a tela mostrou "O serviço de imagens não aceitou o envio. Tente novamente mais tarde.", que é a resposta de erro do Cloudinary;
  - a foto do post usa o mesmo adaptador e as mesmas credenciais.
- **Credenciais locais:** o ping da Admin API do Cloudinary (sem efeito colateral) respondeu 200. Foi conferido só o tamanho dos valores, sem imprimi-los: nome da nuvem com 8 caracteres, chave com 15 dígitos e segredo com 27 caracteres, sem espaços nem aspas.
- **Conclusão:** as variáveis do Cloudinary no Render estão diferentes das locais (tarefa 3.3).

## Item 2: mensagens

- O aviso para quem não se segue era "Para conversar, vocês precisam se seguir mutuamente e as duas contas devem estar ativas."
- Publicação no Xano (backup em `Codeboxd-backups/xano-regra-mensagens-20261218`, fora do repositório):
  - a prévia mostrou só 3 atualizações e nenhuma exclusão;
  - depois de aplicar, nenhum outro documento mudou;
  - o envio aparece diferente na leitura de volta só porque o export omite os padrões `= 0`.
- **Teste pela API, com pausa de 3 s entre as chamadas:**
  - A não segue C, e C segue A;
  - A abriu a conversa com C (`can_send` true) e enviou a mensagem 12;
  - C entrou depois, viu a conversa na caixa de entrada, leu a mensagem e pode responder.

## Item 4: busca

TMDB, busca "Doomsday": "Vingadores: Doutor Destino" (original "Avengers: Doomsday"), com popularidade 1623,6 e 470 votos. Os outros "Doomsday" ficam abaixo de 11.

Antes da correção, títulos exatos ganhavam 3 pontos e "Avengers: Doomsday" ganhava 2. Os 6 primeiros resultados com a nova relevância, buscando em todas as fontes reais:

| Busca | 1º | 2º | 3º |
| --- | --- | --- | --- |
| Doomsday | Vingadores: Doutor Destino (2026) | Juízo Final (2008) | Doomsday (2099), livro |
| Batman | Batman (2022) | Batman (1989) | Batman e Robin (1966) |
| Duna | Duna (2021) | Duna (1984) | Duna: Parte Três (2026) |
| Naruto | Naruto (2002), anime | Naruto: Shippuuden | Naruto (2002), série |
| Homem Aranha | Homem-Aranha (2002) | Homem-Aranha: Um Novo Dia | Sem Volta Para Casa |
| Harry Potter | livros da série | — | — |

## Validação no site publicado depois do merge (#68) e da correção das variáveis no Render

O usuário recopiou as três variáveis do Cloudinary no Render. Conta de teste A (1440 px), exceto onde indicado.

- **Perfil:** o botão "Preparar" não existe mais.
  - Escolher a foto e o banner mostrou "Selecionada" e "Banner selecionado". Ao salvar: dois `POST /_upload` com 200 e a mensagem "Perfil atualizado".
  - Depois de recarregar, o perfil mostra as duas imagens no Cloudinary (`codeboxd/avatars/u62/…` e `codeboxd/banners/u62/…`).
- **Feed:** a publicação com imagem foi criada sem erro.
  - Depois de recarregar, o post continua com a imagem do Cloudinary. Foi apagado em seguida, como limpeza.
- **Mensagens pela tela:**
  - A, que não segue C, clicou em "Mensagem" no perfil de C e enviou sem erro.
  - C entrou depois, a 390 px, e leu a mensagem.
- **Busca "Doomsday":** "Vingadores: Doutor Destino" (*Avengers: Doomsday*) aparece antes de "Juízo Final".
- **Listas:** criar lista, buscar "Duna", adicionar a obra e excluir a lista funcionaram. A lista foi excluída como limpeza.
