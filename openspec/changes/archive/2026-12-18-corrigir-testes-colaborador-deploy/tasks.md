## 1. Investigação

- [x] 1.1 Reproduzir os quatro relatos no site publicado com conta de teste e identificar as causas. [Evidência](validation/investigacao-2026-12-18.md).

## 2. Mensagens

- [x] 2.1 Elegibilidade sem seguir mútuo no Xano (`Messages/eligibility` e os dois POST), avisos do app sem "contas ativas", testes ajustados (101 testes de mensagens OK).
- [x] 2.2 Publicar no Xano com backup, prévia e leitura de volta; teste pela API: A (que não segue C) abre conversa e envia, e C, que estava offline, entra, vê e lê. [Evidência](validation/investigacao-2026-12-18.md).

## 3. Uploads (itens 1 e 3)

- [x] 3.1 Perfil prepara foto e banner ao escolher, sem "Preparar"; teste dos hooks do seletor.
- [x] 3.2 Log da recusa do Cloudinary sem credenciais; testes `tests/test_cloudinary_rejection_log.py`.
- [x] 3.3 O usuário confere as três variáveis do Cloudinary no Render; depois, no site publicado: trocar foto de perfil, adicionar banner, publicar imagem no feed e recarregar a página. Feito em 18/12/2026 depois da correção no Render: perfil, banner e feed com imagem persistem após recarregar. [Evidência](validation/investigacao-2026-12-18.md).

## 4. Busca

- [x] 4.1 Popularidade por fonte e relevância combinada; testes `tests/test_search_popularity.py`; conferido com resultados reais ("Doomsday" traz "Vingadores: Doutor Destino" / *Avengers: Doomsday* em 1º).
- [x] 4.2 Conferir no site publicado depois do deploy. 18/12/2026: "Doomsday" traz Vingadores: Doutor Destino antes de Juízo Final.

## 5. Fechamento

- [x] 5.1 Suíte completa (1017 OK) e `reflex compile` aprovados; listas sem mudança (testes de listas aprovados).
- [x] 5.2 Depois do deploy: criar lista e adicionar obra no site publicado, e repetir os cenários do colaborador. 18/12/2026: todos aprovados (perfil, banner, feed, mensagem para conta offline, busca e listas).
