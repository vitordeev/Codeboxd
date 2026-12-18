## 1. Xano

- [x] 1.1 Criar a tabela `user_block` com par único e índices.
  - 18/12/2026: `xano/table/user_block.xs` (guid `CBUserBlockTable20261218`). Evidência: `tests/test_member_blocks.py` (índices e guid único). Implementação local; publicação em 3.2.
- [x] 1.2 Criar `GET /blocks`, `PUT /blocks/{user_id}` (desfaz seguir nos dois sentidos) e `DELETE /blocks/{user_id}`, idempotentes e com sessão verificada.
  - 18/12/2026: `blocks_GET.xs` (`CBBlocksList20261218`), `blocks_user_id_PUT.xs` (`CBBlocksAdd20261218`; trava as duas contas em ordem fixa, menor ID e depois maior), `blocks_user_id_DELETE.xs` (`CBBlocksRemove20261218`). Evidência: `tests/test_member_blocks.py` e `tests/test_session_revocation.py` (inventário 57 → 60 rotas autenticadas).
- [x] 1.3 Fazer `follows/{user_id}` PUT recusar seguir com bloqueio em qualquer sentido.
  - 18/12/2026: verificação dentro da transação, depois da trava da conta, com recusa genérica 403 "Operação não permitida.". Evidência: `tests/test_member_blocks.py`.
- [x] 1.4 Incluir o bloqueio em `Messages/eligibility`, nas rotas de abrir e enviar, e omitir da caixa de entrada de quem bloqueou as conversas com bloqueados.
  - 18/12/2026: `eligibility` devolve `blocked` e o motivo `not_mutual` (igual a quem não se segue, para não revelar o bloqueio); `conversations` POST e envio recusam com 403 genérico; `conversations` GET pula conversas com quem a sessão bloqueou (a página pode vir com menos itens). Evidência: `tests/test_member_blocks.py` (lambda executado com Node) e `tests/test_private_messages_contracts.py`.

## 2. Reflex

- [x] 2.1 Estado de bloqueio carregado com a sessão e limpo ao trocar de sessão; ações de bloquear/desbloquear com confirmação e erros tratados.
  - 18/12/2026: `SocialState.load_relations` (on_load de feed, comunidade, perfil e mensagens; 404 antes da publicação mantém o estado), `ask_block`/`confirm_block`/`set_block_confirm_open`, limpeza em `_reset_personal`. Evidência: `tests/test_member_blocks.py` (estado com `_call` simulado).
- [x] 2.2 Componente de menu da foto (Seguir/Deixar de seguir, Mensagem, Bloquear/Desbloquear) acessível por mouse, clique/toque e teclado; nunca para a própria conta nem para visitantes.
  - 18/12/2026: `profile_actions` e `block_confirm_dialog` em `Codeboxd_main/pages/social.py` (popover do Radix controlado por `profile_menu_key`; abre com `on_mouse_enter`, clique/toque e Enter/Espaço; Esc e clique fora fecham; sair do menu com o mouse fecha). Evidência: `tests/test_member_blocks.py` (renderização das páginas e condições). Verificação visual em 3.3.
- [x] 2.3 Aplicar o menu nos posts do feed, na comunidade e listas de seguidores, no topo do perfil e no cabeçalho da conversa; mostrar no perfil o aviso de bloqueio com opção de desbloquear.
  - 18/12/2026: feed (autor do post), comunidade/seguidores/seguindo (cartão ganhou foto), topo do perfil e cabeçalho da conversa; aviso com "Desbloquear" no perfil e na conversa. Evidência: `tests/test_member_blocks.py`. Verificação visual em 3.3.

## 3. Validação

- [x] 3.1 Testes de contrato das rotas Xano e testes de estado; suíte completa e compilação. 18/12/2026: 933 testes OK; app em execução recompilou sem erro. [Evidência](validation/publicacao-xano-2026-12-18.md).
  - 18/12/2026: `tests/test_member_blocks.py` (23 testes) e suíte completa com serviços reais desligados: `Ran 933 tests ... OK`. As páginas foram montadas e renderizadas em Python sem erro. Pendente: compilação pelo app em execução (não rodar `reflex compile` em paralelo ao servidor).
- [x] 3.2 Publicar no Xano com backup e prévia; teste de API sem efeitos colaterais. 18/12/2026: publicado com backup e prévia, 0 outros documentos alterados; API sem efeitos colaterais conferida. [Evidência](validation/publicacao-xano-2026-12-18.md).
- [x] 3.3 Teste em navegador com duas contas: bloquear, recusa de seguir e de mensagem, desbloquear; menu em 1440px e 390px. 18/12/2026: navegador 1440 (hover, bloquear, desbloquear) e 390 (toque); recusas de seguir e de mensagem com a conta bloqueada conferidas por API com duas contas. Achado menor do diálogo transferido para `verificacoes-pos-lancamento` 3.1. [Evidência](validation/aceite-integrado-2026-12-18.md).
