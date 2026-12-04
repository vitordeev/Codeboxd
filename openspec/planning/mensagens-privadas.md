# Planejamento futuro de mensagens privadas

Proposta para uma entrega futura do CodeBoxd. O primeiro recorte considera conversas individuais entre membros autenticados e ativos, com envio de texto, caixa de entrada e histórico paginado. Grupos, anexos, notificações e atualização em tempo real ficam para avaliação posterior.

## Desenho preliminar

- Xano mantém conversas, participantes e mensagens. Uma identidade única por par de membros evita conversas duplicadas. A API deriva o remetente da sessão e verifica participação em cada leitura ou escrita.
- O Reflex oferece caixa de entrada e tela de conversa. O envio preserva o rascunho em caso de falha e usa uma chave de operação para evitar duplicatas em nova tentativa. O histórico usa ordenação estável e paginação por cursor.
- A denúncia aproveita o tipo de alvo message da moderação existente. O servidor valida acesso à mensagem e guarda somente o contexto necessário para análise. A política de retenção, bloqueio, início de conversa e acesso da moderação precisa ser definida antes da implementação.

## Critérios de aceite propostos

1. Duas contas de teste conseguem iniciar uma conversa, trocar mensagens e recuperar o histórico após recarga.
2. Uma terceira conta não consegue listar a conversa, ler mensagens ou enviar usando o ID da conversa.
3. Uma nova tentativa de envio com a mesma chave produz uma única mensagem.
4. Uma falha de envio mantém o rascunho disponível. A paginação não repete nem omite mensagens.
5. Uma denúncia preserva o contexto mínimo e não expõe a conversa na área pública.

Quando a implementação for autorizada, abrir uma change com os contratos, as decisões de privacidade e as tarefas de validação local, API e navegador.
