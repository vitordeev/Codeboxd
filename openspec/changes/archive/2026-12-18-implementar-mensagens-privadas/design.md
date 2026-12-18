## Desenho

- Xano mantém conversas e mensagens. Um par ordenado de IDs com restrição única garante uma conversa por dupla. O servidor deriva o remetente da sessão e verifica participação e permissões em cada leitura e escrita.
- A caixa de entrada é ordenada por atividade. O histórico usa cursor por timestamp e ID para desempatar registros com a mesma data. O histórico e as prévias ficam restritos aos participantes.
- Uma chave de operação única por remetente e conversa torna a repetição do envio idempotente. Reutilizar a chave com outro corpo deve gerar conflito. O Reflex preserva o rascunho até a confirmação e limpa o estado privado ao trocar de sessão.
- A denúncia usa o tipo message. O Xano verifica acesso à mensagem e monta o contexto a partir do registro persistido. A fila existente recebe somente o contexto necessário.
- Antes da implementação, decidir quem pode iniciar conversas, como bloqueio e desativação afetam envio e leitura, quais são os limites de texto e envio, retenção e acesso de moderação.
- Testar com três contas descartáveis: dois participantes e uma terceira conta. Validar a fila com conta administrativa separada. Registrar resultados locais, API e navegador separadamente.

## Decisões de política (17/12/2026)

Decididas pelo agente com a autonomia total delegada pelo usuário nesta data. São padrões conservadores e podem ser revistas antes da publicação.

1. **Quem inicia (1.1):** só membros ativos que se seguem mutuamente. Ninguém conversa consigo mesmo. A elegibilidade é verificada no servidor a cada abertura e envio.
2. **Bloqueio (1.2):** o app não tem bloqueio de usuários, e a v1 não cria um. O papel de bloqueio fica com o seguir mútuo: se um dos dois deixar de seguir, nenhum dos dois envia mensagens novas, e o histórico continua legível para ambos. Bloqueio dedicado fica como evolução futura.
3. **Conta desativada, sessão revogada e exclusão (1.3):** uma conta `disabled` não lê nem envia. A outra pessoa continua lendo o histórico, vê o participante como "Conta desativada" e não pode enviar. Sessão revogada ou expirada recebe 401 e limpa o estado privado. Não existe exclusão de conta; se vier a existir, segue a regra da desativação.
4. **Texto e frequência (1.4):** de 1 a 2.000 caracteres depois de remover espaços das pontas; quebras de linha preservadas e `\r\n` normalizado para `\n`; texto só com espaços é recusado (422). Limite de 20 envios por minuto por remetente; o excesso recebe 429 com o tempo de espera, e o rascunho é preservado.
5. **Retenção e moderação (1.5):** mensagens ficam enquanto as contas existirem. Não há edição nem exclusão de mensagens na v1. Pedidos de exclusão são atendidos pelo admin, com registro em auditoria. A moderação acessa só o snapshot da denúncia (a mensagem denunciada e até 5 mensagens anteriores da mesma conversa), gravado no momento da denúncia; não há navegação livre pelas conversas.
