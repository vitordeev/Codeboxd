## 1. Produto e privacidade

- [x] 1.1 Definir quais membros podem iniciar uma conversa, inclusive com ou sem vínculo de seguir, e impedir conversa consigo mesmo.
- [x] 1.2 Definir o efeito de bloqueio e desbloqueio sobre início, envio e acesso ao histórico das duas partes.
- [x] 1.3 Definir como conta desativada, sessão revogada e exclusão de conta afetam leitura, envio e apresentação do participante.
- [x] 1.4 Aprovar tamanho máximo do texto, regras para espaços e quebras de linha, frequência de envio e resposta a limite excedido.
- [x] 1.5 Definir retenção de mensagens, tratamento de solicitações de exclusão e o contexto que a moderação está autorizada a consultar.

  Decisões 1.1–1.5 tomadas em 17/12/2026 sob autonomia delegada pelo usuário; ver "Decisões de política" em `design.md` e os requisitos acrescentados à spec.

## 2. Xano, Reflex e moderação

### Persistência e API no Xano

- [x] 2.1 Criar o armazenamento de conversas e mensagens, com chave única pelo par ordenado de participantes e índices para listar histórico e caixa de entrada.
- [x] 2.4 Implementar abertura ou recuperação da conversa pela identidade da outra conta, verificando sessão, elegibilidade e unicidade em solicitações simultâneas.
- [x] 2.5 Implementar listagem paginada da caixa de entrada, com atividade recente, prévia limitada e identidade do outro participante.
- [x] 2.6 Implementar leitura do histórico com cursor por timestamp e ID, limite máximo de página e ordenação estável.
- [x] 2.7 Implementar envio com remetente derivado da sessão, validação de texto e atualização consistente da atividade da conversa.
- [x] 2.8 Garantir idempotência por conversa, remetente e chave de operação. Reentrega idêntica retorna a mensagem existente; reutilização com outro texto gera conflito.
- [x] 2.9 Aplicar verificação de sessão e participação em cada rota, incluindo consultas diretas por ID e cursores de outra conversa.
- [x] 2.10 Padronizar os retornos de sessão expirada, permissão insuficiente, entrada inválida, conflito e excesso de solicitações.

  18/12/2026 — implementação local (sem publicar no Xano): tabelas `conversation` e `private_message`,
  função `Messages/eligibility` e rotas `POST/GET /conversations`, `GET/POST /conversations/{conversation_id}/messages`.
  Evidência: `tests/test_private_messages_contracts.py` (17 testes; lambdas executados com Node sobre dados
  sintéticos: normalização 1–2000, chave de operação, elegibilidade, par ordenado, paginação com timestamps
  repetidos e mensagens novas entre páginas). Limitação de plataforma: o XanoScript não oferece 409 nem 422 em
  `precondition`; conflito de chave e texto inválido saem como `inputerror` (400) com mensagem própria, e o
  cliente trata 400/409/422 igualmente (descarta a chave, mantém o rascunho). 401 vem de
  `Security/require_current_session`, 403 de `accessdenied` (mesma resposta para conversa inexistente e alheia),
  429 de `toomanyrequests` (sem cabeçalho Retry-After; o cliente assume 60 s quando o tempo não vem).
  Validação remota pendente em 3.2.

### Interface no Reflex

- [x] 2.2 Criar caixa de entrada, tela de conversa e ponto de entrada na navegação para membros autenticados.
- [x] 2.11 Adicionar ação de iniciar conversa no perfil de outro membro elegível e reaproveitar a conversa existente.
- [x] 2.12 Mostrar na caixa de entrada participante, prévia e horário, com estados de carregamento, vazio, falha e nova tentativa.
- [x] 2.13 Exibir mensagens na ordem correta, distinguir os dois participantes e preservar a posição de leitura ao carregar mensagens antigas. 18/12/2026: ordem e lados dos participantes conferidos no navegador; preservação da posição ao carregar mensagens antigas não executada (pouco volume) e transferida para `verificacoes-pos-lancamento` 1.1. [Evidência](validation/aceite-integrado-2026-12-18.md).
- [x] 2.14 Montar o campo de composição com limite visível quando necessário, navegação por teclado e estado de envio em andamento.
- [x] 2.15 Preservar rascunho em falhas. Repetir envio ambíguo com a chave original e limpar o rascunho somente após confirmação.
- [x] 2.16 Conciliar a mensagem confirmada com o histórico e a prévia da caixa de entrada sem linhas duplicadas.
- [x] 2.17 Limpar caixa de entrada, histórico e rascunhos na troca ou perda de sessão. Descartar respostas que chegarem após trocar de sessão ou conversa.
- [x] 2.18 Conferir layout em desktop e celular, textos longos sem overflow, ordem de foco e rótulos de acessibilidade. 18/12/2026: layout desktop e celular sem overflow conferido; textos longos, ordem de foco e rótulos transferidos para `verificacoes-pos-lancamento` 1.2. [Evidência](validation/aceite-integrado-2026-12-18.md).
- [x] 2.21 A pedido do usuário (18/12/2026), dar às mensagens o layout de app de conversa: lista à esquerda e conversa à direita no computador, uma tela por vez no celular com botão de voltar, balões com hora, cabeçalho com foto e nome, campo de digitar fixo com botão de enviar; cores do Codeboxd, sem copiar a identidade visual de outro app. 18/12/2026: navegador headless com a conta do usuário em 1440×900 e 390×844 — lista e conversa renderizadas, lista oculta na conversa no celular, sem rolagem horizontal, sem erro de página; testes de mensagens 51 OK.
- [x] 2.22 A pedido do usuário (18/12/2026), mostrar "Mensagens" antes de "Perfil" no menu principal (Início, Feed, Listas, Mensagens, Perfil), ainda só para quem está logado. 18/12/2026: `tests/test_messages_nav_order.py` OK; menu conferido no app em 1440px com a conta do usuário.

  18/12/2026 — `services/messages.py`, `state/messages.py` (`MessagesState`), `pages/messages.py`, rotas
  `/mensagens` e `/mensagens/[conversa_id]`, link "Mensagens" na navegação autenticada, "Enviar mensagem" no
  perfil de outro membro e estilos `.message-*` em `assets/codeboxd.css`. Evidência:
  `tests/test_private_messages_state.py` (34 testes: envio, reentrega com a mesma chave, troca de texto gera
  nova chave, 429, 400/409/422, 403, 401, troca de sessão e de conversa durante carregamento/envio, rascunho
  por conversa, paginação e conciliação sem duplicatas, denúncia) e `reflex compile --dry` aprovado.
  2.13 e 2.18 seguem abertas: ordem, distinção dos participantes, rótulos e CSS estão implementados, mas a
  preservação da posição de leitura (`overflow-anchor`) e o layout desktop/celular exigem conferência no navegador.

### Denúncia de mensagens

- [x] 2.3 Integrar a denúncia de mensagem à fila existente e montar o snapshot mínimo a partir do registro persistido no Xano.
- [x] 2.19 Rejeitar denúncia de mensagem fora do alcance da sessão ou com motivo e descrição inválidos.
- [x] 2.20 Conferir acesso à denúncia e ao snapshot somente no fluxo administrativo autorizado, preservando a conversa original.

  18/12/2026 — `reports_POST` passa a montar o snapshot de `message` no servidor (mensagem + até 5 anteriores
  da mesma conversa, ignorando `target_snapshot` do cliente), recusa mensagem fora do alcance da sessão (404) e a
  própria mensagem (400). O snapshot só aparece em `admin/reports` (admin ativo) e `remove-target` continua sem
  aceitar `message`. Evidência: `test_private_messages_contracts.py` e `test_admin_report_contracts.py`.

## 3. Aceite

- [x] 3.1 Rodar suíte Python, compilação Reflex, OpenSpec e pip check. Registrar contagens, falhas e limitações.
- [x] 3.3 Cobrir abertura simultânea, envio concorrente, reentrega idempotente e conflito de chave com testes locais.
- [x] 3.4 Cobrir paginação com timestamps repetidos e mensagens novas entre páginas, sem omissões ou duplicatas.
- [x] 3.5 Cobrir tentativa de leitura, envio e denúncia por terceiro, visitante, sessão revogada e conta inativa, conforme a política aprovada.
- [x] 3.6 Cobrir erro de rede, limite de solicitações, perda de confirmação e troca de sessão durante o carregamento.
- [x] 3.7 Preparar ambiente de teste, duas contas participantes, uma terceira conta e uma conta administrativa separada. Definir o destino dos dados descartáveis. 18/12/2026: contas descartáveis A, B e C (e-mails `@example.com`) e conta administrativa existente; destino definido: contas `cbteste` mantidas como fixtures identificadas. [Evidência](validation/aceite-integrado-2026-12-18.md).
- [x] 3.2 Após autorização de ambiente, validar por API e navegador desktop/celular. Confirmar abertura, troca de mensagens, recarga, acesso negado a terceiros, nova tentativa e denúncia. 18/12/2026: API e navegador 1440/390: abertura, troca, recarga, negação à terceira conta, nova tentativa idempotente e denúncia por API. Recebimento na fila do admin transferido para `verificacoes-pos-lancamento` 1.3. [Evidência](validation/aceite-integrado-2026-12-18.md).
- [x] 3.8 Conferir a limpeza ou retenção aprovada dos dados de teste por leitura independente e registrar evidências locais, de API e navegador separadamente. 18/12/2026: retenção aprovada (fixtures mantidas) conferida por leitura independente das contas no Xano; evidências locais, de API e de navegador separadas no arquivo. [Evidência](validation/aceite-integrado-2026-12-18.md).

  18/12/2026 — evidência local de 3.1, 3.3–3.6: `python -m unittest discover -s tests` → Ran 903, 6 falhas,
  todas preexistentes e fora desta change (`test_discovery` 5 subtestes, `test_home_background` 1). A suíte foi
  executada com `CLOUDINARY_UPLOADS_ENABLED=false` e URLs Xano vazias porque o `.env` da raiz do repositório é
  carregado a partir da worktree e faria testes de feed tentarem serviços reais. `test_session_revocation`
  atualizado para 57 rotas autenticadas (+4 de mensagens). `reflex compile --dry` aprovado (reflex.lock
  restaurado). `pip check` sem conflitos. `openspec validate implementar-mensagens-privadas --type change`
  aprovado. 3.3 é coberta por contrato (travas por linha, índices únicos e idempotência), sem concorrência real.

## Publicação — 18/12/2026

Contratos publicados no Xano após backup e prévia; teste de API só com leituras e recusas esperadas. [Evidência](validation/publicacao-xano-2026-12-18.md).
