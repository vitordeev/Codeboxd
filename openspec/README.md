# OpenSpec do Codeboxd

01/12/2026 — O [inventário vigente de pendências](PENDENCIAS.md#inventário-vigente--01122026)
registra os aceites em aberto e a decisão de manter Netlify em espera. A
[normalização da base](changes/archive/2026-12-17-normalizar-base-projeto/tasks.md) registra a
situação das branches e das alterações locais antes de nova implementação.

01/12/2026 — Oito changes com pendências vigentes voltaram ao inventário
ativo com seus IDs originais. Consulte o [registro da reativação](changes/archive/2026-12-17-reativar-pendencias-release/tasks.md)
para o mapeamento dos snapshots e a evidência de validação.

12/11/2026 — Oito changes concluídas foram arquivadas em
`changes/archive/2026-11-12-*`. Seis conjuntos de deltas foram sincronizados
nas specs principais e validados; duas changes sem delta foram arquivadas sem
sync. `gerenciamento-website` encerra o aceite de leitura em 1440/390, buscas
vazias e falha parcial controlada, conforme evidência de 11/11; mutações,
persistência e auditoria reais seguem não comprovadas e exigem change futura,
homologação isolada e autorização específica. `melhorar-mascotes-carregamento`
foi arquivada como reversão: os contratos sincronizados são históricos, não
representam implementação ativa. Registros abaixo preservam os estados históricos.

11/11/2026 — **develop sincronizada no origin por solicitação do usuário:**
[ponto de continuação, commits e validação](changes/archive/2026-11-12-salvar-checkpoints-sincronizar-develop/retomada-2026-11-11.md).
Cloudinary e primeiro lote UI integrados por `integration/salvar-develop-20261111`;
632 testes, compile e OpenSpec padrão 34/34 aprovados. As cópias históricas têm
checkpoints próprios; performance preservada. [Recibo de publicação](changes/archive/2026-11-12-salvar-checkpoints-sincronizar-develop/publicacao-2026-11-11.json)
confirma o push sem force e develop local limpa por fast-forward. Registros abaixo
descrevem suas etapas anteriores; UI 3/26 e Cloudinary 3/17 continuam abertas.

11/11/2026 — **Continuação local UI/UX após aprovação:** primeiro lote em
`task/ui-foundations-20261111`, base `faa655f`, worktree
`.local/worktrees/ui-foundations-20261111`. [Fundamentos e carrosséis](changes/archive/2026-11-18-modernizar-ui-ux-codeboxd/validation/fundamentos-carrosseis-2026-11-11.md):
baseline, tokens/piloto de login e arrasto reutilizável, **3/26 tarefas**.
Aceite de toda a UI, Cloudinary, Xano e publicação continuam pendentes. Os
registros de passagem abaixo são históricos; este lote está local e não foi
enviado para outra máquina. Trabalho anterior preservado em suas worktrees.

Registro histórico da etapa de planejamento, anterior à aprovação e ao lote acima:

11/11/2026 — **Planejamento Cloudinary + UI/UX, aguardando aprovação:**
[relatório da rodada](planning/cloudinary-uiux-2026-11-11.md).
Cloudinary existente detalhada sem duplicação: marcos originais 3/5 preservados,
checklist desdobrado 3/17. Nova `modernizar-ui-ux-codeboxd`: 0/26, identidade
preta/amarela e mascotes ativos preservados; Lume segue revertido. Apenas
documentação, sem implementação/ativação/publicação. Histórico abaixo mantido.

11/11/2026 — **Passagem para outra máquina:** usar a branch
`handoff/retomada-20261111` e ler [instruções de continuação](changes/archive/2026-12-17-preparar-homologacao-xano-admin/passagem-equipe-2026-11-11.md).
Conjunto desta sessão consolidado sem merge em develop/main; performance
pré-existente preservada à parte em `wip/performance-preservada-20261111`.
Configurações privadas, credenciais, ZIPs e capturas reais não são publicados.

11/11/2026 — [Ponto de retomada salvo a pedido do usuário](changes/archive/2026-12-17-preparar-homologacao-xano-admin/retomada-2026-11-11.md):
diretórios/branches, evidências, testes e bloqueio Xano consolidados. Continuar
na worktree homologacao-xano-20261111; trabalhos de e-mail, admin, Cloudinary e
performance permanecem separados e não commitados. Checkpoint privado indicado
no ponto de retomada. Aguardar retorno do usuário, sem novas operações remotas.

11/11/2026 — [Preparação de homologação Xano](changes/archive/2026-12-17-preparar-homologacao-xano-admin/validation.md):
pacote local com 32 contratos e configuração separada, sete testes específicos e
573 na suíte aprovados. Obtenção remota bloqueada: sandbox 500, novo workspace
403/ACCESS_DENIED e ausência confirmada após tentativa. Change 4/8; sem ambiente
isolado disponível, publicação ou cópia de dados. Não usar live como fallback.

11/11/2026 — [Homologação administrativa de leitura](changes/archive/2026-11-12-gerenciamento-website/validation/resultado-leituras-2026-11-11.md):
navegador real aprovado em 1440/390px para sete áreas e estados vazios; falhas de
dashboard injetadas só localmente. 53 chamadas remotas observadas, zero 429,
sem mutações administrativas. 9.2 segue aberta, 33/34; ensaio não autoriza A2–A4.
Branch própria task/admin-readiness-20261111, sem push/merge/arquivo.

11/11/2026 — [Recebimento, troca e novo login confirmados pelo usuário](changes/archive/2026-11-17-recuperar-senha-codigo-6-digitos/validation/aceite-usuario-2026-11-11.md).
Persistência do cadastro conferida; sem medição comparativa de entrega nem
correção do alinhamento SPF/DKIM. Critérios restantes do ciclo preservados;
recuperação 9/11, SendGrid 4/5 e experiência do e-mail 4/5. Retomada administrativa
preparada separadamente, sem autorização de mutações remotas.

11/11/2026 — [Executor de recuperação adaptado](changes/archive/2026-11-17-recuperar-senha-codigo-6-digitos/validation/executor-dois-codigos-2026-11-11.md):
restauração por segundo código e credencial exclusiva, sem retry de escrita.
14 testes simulados aprovados; ensaio real aguarda autorização específica e
conta/caixa controlada. Nenhuma tarefa funcional encerrada por preparação local.

11/11/2026 — [Revisão de aceite de e-mail e recuperação](changes/archive/2026-11-17-integrar-sendgrid-recuperacao/aceite-2026-11-11.md):
fetch e leitura confirmam develop em `29d0456`, main remota em `42ff4dd`, com PRs
#31/#32 integradas. Os registros de 10/11 sobre PR ainda não criada são históricos.
SendGrid 4/5, experiência do e-mail 4/5 e recuperação 9/11, sem fechamento por
simulação. Remetente verificado, zero domínios autenticados; ciclo controlado e
comparação de entrega pendentes. Trabalho isolado em branch própria, sem escrita
remota, push ou arquivo. O quadro de status vigente foi reconciliado em 14/11;
os números registrados nesta rodada permanecem históricos.

10/11/2026 - [Auditoria de branches e integracao](changes/otimizar-performance-app/validation/integracao-develop-2026-11-10.md): branch publicada; PR aguarda criacao em sessao autenticada. Base `origin/develop` 4a7cabe. Administracao 33/34 e performance 17/37; sem merge em main. P0 movel continua pendente.

10/11/2026 — [Ambiente Cloudinary preparado](changes/hospedar-imagens-publicacoes-cloudinary/validation.md): variáveis privadas com flag false, adaptador de upload assinado e 11 testes locais aprovados; dependências existentes íntegras. Conta/credenciais, integração de posts/URL no Xano e validação real ainda pendentes. Fluxo atual de anexos preservado até ativação validada.

10/11/2026 — [Restrições de redefinição reforçadas](changes/archive/2026-11-12-reforcar-restricoes-redefinicao-senha/validation.md): endpoint final exige credencial exclusiva de recuperação, política 8..128/confirmação e senha diferente da atual sob lock. Feedback por etapa e limpeza seletiva da sessão local. Publicado um endpoint; 511 testes locais e 20 checks reais passaram, fixture removida sem envio de e-mail. Limites e inventário documentados.

10/11/2026 — [Recuperação exige conta ativa](changes/archive/2026-11-12-impedir-recuperacao-email-sem-conta/validation.md): por solicitação do usuário, endereço sem cadastro/inativo retorna 404 e permanece na primeira etapa. Publicado um endpoint com backup; 16 testes e compilação aprovados, API e navegador real confirmaram rejeição sem envio. Decisão anterior de avanço genérico substituída; falha de envio também não gera sucesso falso.

10/11/2026 — [E-mail de recuperação redesenhado e atraso diagnosticado](changes/archive/2026-11-17-melhorar-email-recuperacao/validation.md): HTML/texto publicados no endpoint, 14 testes e sandbox aprovados, feedback imediato e cooldown local. SendGrid revela adiamentos Gmail 421 4.7.32 por alinhamento SPF/DKIM; entregas existentes em 27s/70s e outra pendente. Corrigir causa depende de domínio próprio autenticado; redução real de entrega não comprovada.

10/11/2026 — [Página de recuperação simplificada](changes/archive/2026-11-12-simplificar-pagina-recuperacao/validation.md): uma etapa por vez, sem e-mail duplicado, cartão compacto e confirmação final com login. Doze testes e compilação aprovados; etapa inicial conferida no navegador em 390/1440px sem overflow. Sem novos envios ou alterações remotas.

10/11/2026 — [SendGrid para recuperação](changes/archive/2026-11-17-integrar-sendgrid-recuperacao/validation.md): remetente verificado e integração publicada no Xano após backup/prévia de um endpoint. Chave/remetente privados conferidos e demais variáveis preservadas; sete testes locais passaram. Aceitação de envio, recebimento e ciclo completo ainda pendentes; histórico Resend preservado.

08/11/2026 — [Mascotes Lume e carregamento revertidos](changes/archive/2026-11-12-melhorar-mascotes-carregamento/validation.md) a pedido do usuário. Bonecos e carregamento anteriores restaurados; integração da logo preservada. A entrega e suas evidências são históricas, sem aplicação atual.

09/11/2026 — [relatório consolidado após o ensaio administrativo local](changes/archive/2026-11-12-gerenciamento-website/validation/relatorio-projeto-2026-11-09.md):
48 testes aprovados (22 do executor novo + 26 guardas), sem acesso Xano ou
alteração funcional. Permanecem administração 33/34, performance 17/37 e
recuperação 8/10. Destino e A2–A4 ainda precisam de decisão específica.

09/11/2026 — retomada administrativa posterior ao registro de contexto abaixo:
A0 de inventário e login/leitura limitada A1 autorizados e executados; preparação
de [guardas locais](changes/archive/2026-11-12-gerenciamento-website/validation/guardas-locais-2026-11-09.md)
com 26 testes offline aprovados. A2–A4 continuam sem autorização, sem escrita
administrativa; 9.2 permanece aberta, 33/34. O registro de contexto a seguir
preserva o estado de sua própria rodada anterior à autorização de A0/A1.

09/11/2026 — [contexto atualizado e plano de performance](changes/otimizar-performance-app/validation/retomada-2026-11-09.md):
PR #28 integrado em develop (a21c806), sem concluir o aceite administrativo 9.2.
Administração 33/34, performance 17/37 e recuperação 8/10. Próxima preparação:
baseline/metas de performance 1.3/1.5; A0–A4 permanecem sem execução autorizada.

09/11/2026 — análise retomada e consolidada, sem otimizações: [diagnóstico e plano técnico para revisão](changes/otimizar-performance-app/validation/diagnostico-plano-performance-2026-11-09.md). 36 navegações reais preservadas (20 Home +16 leituras de membro); oito novas em 390 px. Metas propostas, não aprovadas; performance 17/37, administração 33/34. Processos de medição encerrados.


09/11/2026 — análise de performance pausada por solicitação do usuário. [Contexto, 28 amostras reais e retomada](changes/otimizar-performance-app/validation/pausa-analise-2026-11-09.md). Home em 1440/390 e leituras desktop de membro; critérios incompletos preservados. Processos de medição encerrados, sem otimizações ou escritas administrativas. Performance 17/37; administração 33/34.

05/11/2026 - Aplicacao atualizada em producao local (3030), sem Docker. 494 testes locais, 34 etapas reais desktop/celular e remocao na interface atualizada aprovados; dados descartaveis limpos. Performance 17/37, administracao 33/34 e recuperacao 8/10: **23 tarefas funcionais abertas**. Capa/sinopse mobile corrigida, validada em 20 cenarios e [arquivada](changes/archive/2026-11-05-corrigir-capa-sinopse-mobile/validation.md). [Evidencias e limites desta rodada](changes/otimizar-performance-app/validation/conclusao-2026-11-05.md). Resend: chave restrita ao envio; 401 ao listar dominios nao prova chave invalida. Recebimento/ciclo real de recuperacao continuam pendentes.

04/11/2026 - Conexoes/feed/listas concluida (10/10), specs sincronizadas e
change [arquivada](changes/archive/2026-11-04-corrigir-conexoes-feed-listas/validation/conclusao-2026-11-04.md).
Dashboard administrativo publicado e validado: administracao 33/34,
performance 14/37 e recuperacao 8/10. Restam 26 tarefas funcionais;
os registros datados anteriores preservam seus respectivos estados.
Scaffold corrigir-follow-feed-status-filmes arquivado como supersedido,
sem nova entrega funcional. OpenSpec global: 22/22 validos.


03/11/2026 — [encerramento no estado atual para Git](changes/archive/2026-11-04-corrigir-conexoes-feed-listas/validation/encerramento-2026-11-03.md):
conexões/listas **9/10**, contratos publicados e seis itens migrados para cinco
relações. API e integridade aprovadas, fixtures/rotas temporárias removidas.
Aceite visual continua aberto; rota dinâmica direta retornou 404 no servidor
local. Sem novas implementações após o pedido de encerrar, sem arquivo ou commit.

03/11/2026 — implementação de contratos de conexões/listas autorizada e pronta
localmente: [15 documentos em prévia aprovada, 477 testes e backup/rollback](changes/archive/2026-11-04-corrigir-conexoes-feed-listas/validation/implantacao-2026-11-03.md).
Change agora **7/10** após detalhar a implantação autorizada. Branch e fonte de
teste recusadas pelo plano gratuito; publicação ainda não executada. A escolha
do ambiente de ensaio está pendente. Avaliações e dados remotos não alterados.

03/11/2026 — [conferência das changes e do Xano](changes/archive/2026-11-04-auditar-estado-remoto-changes-abertas/report.md):
acesso administrativo de leitura validado; tabela/função/rotas do novo status
de listas ausentes, feed direto presente e contratos admin/Resend inspecionados.
Flags locais de biblioteca paginada e identidade padrão estão desativadas em
processo novo, divergindo da ativação histórica. Sem migração ou escrita remota;
38 tarefas funcionais continuam abertas. Scaffold sem planejamento falha na
validação global; evidências e próximos passos no relatório.

30/10/2026 — [relatório atualizado das changes](RELATORIO_CHANGES_2026-10-30.md):
quatro entregas concluídas foram sincronizadas/arquivadas, preservando limites
de validação local/remota. Permanecem quatro changes funcionais com **38 tarefas
abertas** e um scaffold sem planejamento. Conexões/feed/listas (1 pendente) e
recuperação de senha (2 pendentes) são as próximas prioridades; o relatório
detalha aplicação manual Xano, contas e caixa de e-mail necessárias.

29/10/2026 — correções locais de seguir, feed e switch das listas padrão na
[change corrigir-conexoes-feed-listas](changes/archive/2026-11-04-corrigir-conexoes-feed-listas/proposal.md).
O backend Xano **não foi alterado**: roteiro de migração/contratos e verificações
em [xano-changes.md](changes/archive/2026-11-04-corrigir-conexoes-feed-listas/xano-changes.md).
O switch depende da aplicação manual desse contrato. Aceite remoto permanece
aberto; [evidências locais](changes/archive/2026-11-04-corrigir-conexoes-feed-listas/validation.md).

28/10/2026 — feed corrigido localmente: foto principal e obra em miniatura,
curtidas com estado/pending e comentários em diálogo contextual. Change
[corrigir-publicacoes-foto-interacoes](changes/archive/2026-10-30-corrigir-publicacoes-foto-interacoes/tasks.md)
com **6/6 tarefas**, 432 testes e oito cenários de navegador fictício aprovados.
[Entrega e limites](changes/archive/2026-10-30-corrigir-publicacoes-foto-interacoes/validation.md).
Sem publicação Xano ou reinício da instância normal; as três changes abaixo
continuam com seus próprios critérios e contagens. Sincronização/arquivo do
feed não executados.

27/10/2026 — busca administrativa corrigida e publicada no Xano, com backup,
dry-run final sem delta e **79 checks reais aprovados** após login admin.
Tarefa 3.1 concluída; administração **22/34**. [Publicação, aceite e limites](changes/archive/2026-11-12-gerenciamento-website/validation/busca-parametros-2026-10-27.md).

Listas: [corrigir-duplicacao-listas-padrao](changes/archive/2026-10-26-corrigir-duplicacao-listas-padrao/tasks.md) foi sincronizada e arquivada em 26/10/2026 com **11/11 tarefas**. Coleção própria separada, públicas agrupadas por autor e identidade estável publicada/ativada. Validação local, API e duas contas reais no navegador, limpeza e limites estão na [conclusão](changes/archive/2026-10-26-corrigir-duplicacao-listas-padrao/validation/conclusao.md). Naquele registro, três changes funcionais mantinham suas pendências e o arquivo reunia 18 entregas/diretórios; a tabela seguinte foi reconciliada após os oito arquivamentos de 12/11, preservando as contagens históricas por rodada.

Estado documental reconciliado em **26/10/2026**, para a AP2.

Continuação de segurança nesta data: [proteger-credenciais-expostas](changes/archive/2026-10-26-proteger-credenciais-expostas/status.md)
está concluída com 9/9 tarefas; a dependência
[revogar-sessoes-apos-troca-senha](changes/archive/2026-10-26-revogar-sessoes-apos-troca-senha/tasks.md)
está concluída com 6/6. TMDB e quatro senhas de teste rotacionados, quinta conta
histórica ausente, revogação publicada e validada em 39 rotas protegidas.
Ambas foram arquivadas em 26/10/2026 por solicitação do usuário, após sincronizar
seis requisitos com as specs principais e conferir tarefas/evidências.
A tabela funcional abaixo preserva as três changes de produto, sem alterar
suas pendências ou contagens.

<a id="estado-atual-14112026"></a>

## Estado atual (18/11/2026)

Frente concluída em 6/6: [piloto no Xano atual](changes/archive/2026-11-18-validar-integracoes-xano-atual/piloto-revisao-2026-11-17.md). O run <id-sanitizado> passou os checks API de persistência/autoria/privacidade; listas 125/126 removidas, usuários 50/51 desativados e auditoria admin confirmada. A limpeza por metadata foi documentada como desvio após perda do token do proprietário; navegador não fez parte do aceite backend.

Fechamento mais recente: [recuperação de senha, 12/12](changes/archive/2026-11-17-recuperar-senha-codigo-6-digitos/validation/fechamento-2026-11-17.md). Restauração autorizada concluída e login/identidade confirmados pela API e pelo usuário. A pendência de restauração dos registros anteriores está resolvida; nenhum novo envio é necessário para esse aceite.

Fechamento posterior nesta data: [e-mail de recuperação, 5/5](changes/archive/2026-11-17-melhorar-email-recuperacao/aceite-final-2026-11-17.md), com recebimento real e comparação qualitativa aceita pelo usuário (“está mais rápido”). Sem comprovação de redução percentual/SLA. A pendência de comparação descrita nos registros anteriores foi encerrada por esse aceite; restauração da conta continua aberta.

O `openspec list --json` confirma **28/63 tarefas concluidas e 35 abertas** nas tres changes funcionais ativas apos o cancelamento de UI/UX. Essa contagem nao representa percentual de conclusao do produto. A change de UI/UX foi cancelada em 18/11, arquivada sem sincronizar deltas e com tarefas incompletas; veja [relatorio de cancelamento](changes/archive/2026-11-18-modernizar-ui-ux-codeboxd/cancelamento-2026-11-18.md). As imagens de referencia em `Imagens/` foram preservadas para a reformulacao futura.


17/11 — Concluída e arquivada [integração SendGrid, 5/5](changes/archive/2026-11-17-integrar-sendgrid-recuperacao/fechamento-2026-11-17.md), com jornada real de recebimento/troca/login e conferência atual do contrato/remetente. As duas changes documentais completas também foram arquivadas. Domínio próprio foi excluído dos pré-requisitos por decisão do usuário; restauração e comparação de entrega continuam nas changes respectivas.

17/11 — [Plano sem novo workspace](changes/archive/2026-11-18-validar-integracoes-xano-atual/matriz-validacao.md): a preparação isolada foi supersedida em 4/8. Os quatro itens remotos restantes não foram entregues e deixaram de ser pré-requisitos. O inventário bruto do CLI inclui essa estratégia histórica: cinco changes funcionais, 39/95 e 56 caixas abertas (quatro supersedidas). O quadro vigente abaixo usa a substituta.

| Change funcional ativa | Concluídas | Abertas | Critério principal ainda pendente |
| --- | ---: | ---: | --- |
| [otimizar-performance-app](changes/otimizar-performance-app/tasks.md) | 18/38 | 20 | Baselines, metas e comparações de jornadas completas em desktop/celular; testes locais simulados não encerram o aceite. [Cache de fichas, 12/11](changes/otimizar-performance-app/validation/cache-fichas-concorrente-2026-11-12.md) |
| [validar-integracoes-xano-atual](changes/archive/2026-11-18-validar-integracoes-xano-atual/tasks.md) | 6/6 | 0 | Aceite API de persistência, autoria, privacidade, limpeza e auditoria concluído. [Relatório e recibos](changes/archive/2026-11-18-validar-integracoes-xano-atual/piloto-revisao-2026-11-17.md) |
| [hospedar-imagens-publicacoes-cloudinary](changes/hospedar-imagens-publicacoes-cloudinary/tasks.md) | 6/17 | Bundle exato de 13 contratos aguarda aprovação para publicação no workspace Xano; flags e uploads seguem desativados. Aceites integrados de banco e navegador continuam pendentes. [Prévia e hashes](changes/hospedar-imagens-publicacoes-cloudinary/xano-contract-preflight-2026-11-18.json) |

`gerenciamento-website` foi arquivada em 34/34 no escopo de leitura aprovado;
isso não comprova mutações administrativas reais. As mudanças de e-mail,
recuperação e homologação têm dependências externas; preparações locais e
simulações não as encerram. Para arquitetura e pendências detalhadas, consulte
[CONTEXTO.md](CONTEXTO.md) e [PENDENCIAS.md](PENDENCIAS.md).

Auditoria de 17/11: **675 testes locais**, compile e pip check aprovados. Contratos de busca têm prévia Xano aprovada, sem publicação. Ver [auditoria e plano de hoje](changes/archive/2026-11-17-finalizar-projeto-2026-11-17/relatorio.md). O avanço UI de 3 para 7 tarefas é anterior a esta sessão.

Atualização de 18/11: Cloudinary segue **6/17**; 756 testes passaram, Reflex compilou, e 13 contratos foram publicados com flags desligadas. Os aceites integrados de Xano e navegador seguem abertos. [Recibo de publicação](changes/hospedar-imagens-publicacoes-cloudinary/xano-contract-execution-2026-11-18.json).

## Entregas arquivadas

12/11/2026 — Oito changes concluídas arquivadas após conferir tarefas:
`gerenciamento-website` (34/34), `salvar-checkpoints-sincronizar-develop`
(6/6), `consolidar-auditoria-backlog` (4/4),
`reforcar-restricoes-redefinicao-senha` (6/6),
`impedir-recuperacao-email-sem-conta` (4/4),
`simplificar-pagina-recuperacao` (3/3), `melhorar-mascotes-carregamento`
(9/9, implementação revertida) e `integrar-logo-codeboxd-referencias` (4/4).
Seis changes tiveram seus 10 deltas sincronizados; as duas sem delta foram
arquivadas sem sincronização. Todas as 29 specs principais passaram na validação.

Fundação (87 tarefas únicas), modelo de dados (37), meias estrelas, listas iniciais,
tradução DeepL, conteúdo obrigatório, correções operacionais e ajustes de feed/listas
têm entregas arquivadas. Os 14 diretórios históricos anteriores são preservados;
fundação e modelo de dados aparecem em duas datas e não são entregas somáveis.
Esta revisão documental foi validada e arquivada em 26/10, chegando a 15 diretórios.
As duas entregas de segurança arquivadas posteriormente nessa data elevam o total a 17.
Nenhuma change funcional ativa está pronta para arquivar.

## Onde consultar

| Documento | Conteúdo |
| --- | --- |
| [RELATORIO_STATUS.md](RELATORIO_STATUS.md) | Entregas e limites atuais |
| [PENDENCIAS.md](PENDENCIAS.md) | Pendências com IDs preservados |
| [CONTEXTO.md](CONTEXTO.md) | Arquitetura e decisões |
| [AMBIENTE.md](AMBIENTE.md) | Ambiente `.venv` e operação local sem Docker |
| [HISTORICO.md](HISTORICO.md) | Rodadas anteriores e decisões substituídas |
| [VALIDACAO.md](VALIDACAO.md) | Validações documentais e limites |
| `specs/` | 30 contratos consolidados |
| `changes/` | Planejamento, tarefas e evidências ativas |
| `changes/archive/` | Entregas históricas, incluindo esta revisão concluída |

## Rotina de trabalho

1. Ler contexto, pendências, histórico e artefatos da change pertinente.
2. Conferir `git status --short` e `openspec list --json`.
3. Criar change com planejamento antes de editar se o pedido não estiver coberto.
4. Distinguir implementação local, testes simulados, API remota e navegador real.
5. Registrar evidências por tarefa; manter critérios não atendidos abertos.
6. Validar change e specs antes de sincronizar/arquivar entregas concluídas.

## Histórico e rastreabilidade

Relatórios datados e evidências preservam o estado de suas próprias rodadas.
Os documentos centrais anteriores a esta reconciliação foram preservados em
[snapshot da revisão](changes/archive/2026-10-26-reconciliar-openspec-ap2/antes/README.txt).
Esses snapshots não são o estado atual. Portas, processos e janelas citados em
evidências históricas não foram verificados como ativos em 26/10.
