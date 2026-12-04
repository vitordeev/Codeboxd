## Desenho

- Xano mantém conversas e mensagens. Um par ordenado de IDs com restrição única garante uma conversa por dupla. O servidor deriva o remetente da sessão e verifica participação e permissões em cada leitura e escrita.
- A caixa de entrada é ordenada por atividade. O histórico usa cursor por timestamp e ID para desempatar registros com a mesma data. O histórico e as prévias ficam restritos aos participantes.
- Uma chave de operação única por remetente e conversa torna a repetição do envio idempotente. Reutilizar a chave com outro corpo deve gerar conflito. O Reflex preserva o rascunho até a confirmação e limpa o estado privado ao trocar de sessão.
- A denúncia usa o tipo message. O Xano verifica acesso à mensagem e monta o contexto a partir do registro persistido. A fila existente recebe somente o contexto necessário.
- Antes da implementação, decidir quem pode iniciar conversas, como bloqueio e desativação afetam envio e leitura, quais são os limites de texto e envio, retenção e acesso de moderação.
- Testar com três contas descartáveis: dois participantes e uma terceira conta. Validar a fila com conta administrativa separada. Registrar resultados locais, API e navegador separadamente.
