# Publicação no Xano e teste de API — 18/12/2026

## Revisão antes de publicar

- `reports_POST.xs`: a versão publicada não tinha o ramo `review` (denúncia de avaliação) que já estava na main; a publicação o inclui. Nenhum trecho existia só no Xano. Restaurados os acentos de quatro mensagens de erro ("Obra não encontrada." etc.), que estavam sem acento no repositório e com acento no Xano.
- As rotas de conversa exigiam `account_status == "active"`; alinhadas a `!= "disabled"`, o padrão das demais ações de membro (status vazio conta como ativo). Teste de contrato ajustado.
- Suíte completa com flags Cloudinary desligadas e URLs Xano vazias (para não chamar serviços reais): 903 testes, só as 6 falhas preexistentes de busca. Testes de mensagens: 51 OK.

## Publicação

- Backup do workspace antes da prévia e antes da aplicação, fora do repositório.
- Prévia (`multidoc/dry-run`): 7 criações (tabelas `conversation` e `private_message`, função `Messages/eligibility`, 4 rotas `conversations*`) e 1 atualização (`reports POST`).
- Aplicação: leitura de volta com 0 outros documentos alterados. Diferenças restantes são só de exportação (padrões omitidos como `= 0` e `metadata: true`, ordem de `output`, formatação da tabela).

## Teste de API (conta do usuário, sem criar dados)

| Chamada | Resultado |
| --- | --- |
| `GET /conversations` | 200, caixa vazia, formato `items/next_page/page/per_page` |
| `POST /conversations` consigo mesmo | 400 |
| `POST /conversations` com membro não mútuo | 403 |
| `GET /conversations/999999/messages` | 403 (não revela existência) |
| `POST /conversations/999999/messages` | 403 |

Nenhuma conversa ou mensagem foi criada. A conta tem 2 seguidores mútuos, candidatos ao teste em navegador.

## Pendente

Troca real de mensagens, recarga, acesso negado a terceiro, nova tentativa e denúncia em navegador desktop/celular (3.2, 2.13, 2.18), com contas preparadas (3.7) e limpeza dos dados de teste (3.8).
