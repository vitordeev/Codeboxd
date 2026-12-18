## 1. Xano

- [ ] 1.1 Criar a tabela `user_block` com par único e índices.
- [ ] 1.2 Criar `GET /blocks`, `PUT /blocks/{user_id}` (desfaz seguir nos dois sentidos) e `DELETE /blocks/{user_id}`, idempotentes e com sessão verificada.
- [ ] 1.3 Fazer `follows/{user_id}` PUT recusar seguir com bloqueio em qualquer sentido.
- [ ] 1.4 Incluir o bloqueio em `Messages/eligibility`, nas rotas de abrir e enviar, e omitir da caixa de entrada de quem bloqueou as conversas com bloqueados.

## 2. Reflex

- [ ] 2.1 Estado de bloqueio carregado com a sessão e limpo ao trocar de sessão; ações de bloquear/desbloquear com confirmação e erros tratados.
- [ ] 2.2 Componente de menu da foto (Seguir/Deixar de seguir, Mensagem, Bloquear/Desbloquear) acessível por mouse, clique/toque e teclado; nunca para a própria conta nem para visitantes.
- [ ] 2.3 Aplicar o menu nos posts do feed, na comunidade e listas de seguidores, no topo do perfil e no cabeçalho da conversa; mostrar no perfil o aviso de bloqueio com opção de desbloquear.

## 3. Validação

- [ ] 3.1 Testes de contrato das rotas Xano e testes de estado; suíte completa e compilação.
- [ ] 3.2 Publicar no Xano com backup e prévia; teste de API sem efeitos colaterais.
- [ ] 3.3 Teste em navegador com duas contas: bloquear, recusa de seguir e de mensagem, desbloquear; menu em 1440px e 390px.
