## 1. Produto e privacidade

- [x] 1.1 Definir quais membros podem iniciar uma conversa, inclusive com ou sem vínculo de seguir, e impedir conversa consigo mesmo.
- [x] 1.2 Definir o efeito de bloqueio e desbloqueio sobre início, envio e acesso ao histórico das duas partes.
- [x] 1.3 Definir como conta desativada, sessão revogada e exclusão de conta afetam leitura, envio e apresentação do participante.
- [x] 1.4 Aprovar tamanho máximo do texto, regras para espaços e quebras de linha, frequência de envio e resposta a limite excedido.
- [x] 1.5 Definir retenção de mensagens, tratamento de solicitações de exclusão e o contexto que a moderação está autorizada a consultar.

  Decisões 1.1–1.5 tomadas em 17/12/2026 sob autonomia delegada pelo usuário; ver "Decisões de política" em `design.md` e os requisitos acrescentados à spec.

## 2. Xano, Reflex e moderação

### Persistência e API no Xano

- [ ] 2.1 Criar o armazenamento de conversas e mensagens, com chave única pelo par ordenado de participantes e índices para listar histórico e caixa de entrada.
- [ ] 2.4 Implementar abertura ou recuperação da conversa pela identidade da outra conta, verificando sessão, elegibilidade e unicidade em solicitações simultâneas.
- [ ] 2.5 Implementar listagem paginada da caixa de entrada, com atividade recente, prévia limitada e identidade do outro participante.
- [ ] 2.6 Implementar leitura do histórico com cursor por timestamp e ID, limite máximo de página e ordenação estável.
- [ ] 2.7 Implementar envio com remetente derivado da sessão, validação de texto e atualização consistente da atividade da conversa.
- [ ] 2.8 Garantir idempotência por conversa, remetente e chave de operação. Reentrega idêntica retorna a mensagem existente; reutilização com outro texto gera conflito.
- [ ] 2.9 Aplicar verificação de sessão e participação em cada rota, incluindo consultas diretas por ID e cursores de outra conversa.
- [ ] 2.10 Padronizar os retornos de sessão expirada, permissão insuficiente, entrada inválida, conflito e excesso de solicitações.

### Interface no Reflex

- [ ] 2.2 Criar caixa de entrada, tela de conversa e ponto de entrada na navegação para membros autenticados.
- [ ] 2.11 Adicionar ação de iniciar conversa no perfil de outro membro elegível e reaproveitar a conversa existente.
- [ ] 2.12 Mostrar na caixa de entrada participante, prévia e horário, com estados de carregamento, vazio, falha e nova tentativa.
- [ ] 2.13 Exibir mensagens na ordem correta, distinguir os dois participantes e preservar a posição de leitura ao carregar mensagens antigas.
- [ ] 2.14 Montar o campo de composição com limite visível quando necessário, navegação por teclado e estado de envio em andamento.
- [ ] 2.15 Preservar rascunho em falhas. Repetir envio ambíguo com a chave original e limpar o rascunho somente após confirmação.
- [ ] 2.16 Conciliar a mensagem confirmada com o histórico e a prévia da caixa de entrada sem linhas duplicadas.
- [ ] 2.17 Limpar caixa de entrada, histórico e rascunhos na troca ou perda de sessão. Descartar respostas que chegarem após trocar de sessão ou conversa.
- [ ] 2.18 Conferir layout em desktop e celular, textos longos sem overflow, ordem de foco e rótulos de acessibilidade.

### Denúncia de mensagens

- [ ] 2.3 Integrar a denúncia de mensagem à fila existente e montar o snapshot mínimo a partir do registro persistido no Xano.
- [ ] 2.19 Rejeitar denúncia de mensagem fora do alcance da sessão ou com motivo e descrição inválidos.
- [ ] 2.20 Conferir acesso à denúncia e ao snapshot somente no fluxo administrativo autorizado, preservando a conversa original.

## 3. Aceite

- [ ] 3.1 Rodar suíte Python, compilação Reflex, OpenSpec e pip check. Registrar contagens, falhas e limitações.
- [ ] 3.3 Cobrir abertura simultânea, envio concorrente, reentrega idempotente e conflito de chave com testes locais.
- [ ] 3.4 Cobrir paginação com timestamps repetidos e mensagens novas entre páginas, sem omissões ou duplicatas.
- [ ] 3.5 Cobrir tentativa de leitura, envio e denúncia por terceiro, visitante, sessão revogada e conta inativa, conforme a política aprovada.
- [ ] 3.6 Cobrir erro de rede, limite de solicitações, perda de confirmação e troca de sessão durante o carregamento.
- [ ] 3.7 Preparar ambiente de teste, duas contas participantes, uma terceira conta e uma conta administrativa separada. Definir o destino dos dados descartáveis.
- [ ] 3.2 Após autorização de ambiente, validar por API e navegador desktop/celular. Confirmar abertura, troca de mensagens, recarga, acesso negado a terceiros, nova tentativa e denúncia.
- [ ] 3.8 Conferir a limpeza ou retenção aprovada dos dados de teste por leitura independente e registrar evidências locais, de API e navegador separadamente.
