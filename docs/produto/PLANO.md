# Plano e roteiro

Atualizado em 18/12/2026, véspera do lançamento de 19/12/2026.

## 1. O que já foi entregue em dezembro de 2026

Resumo das changes arquivadas em `openspec/changes/archive/2026-12-17-*` e `2026-12-18-*`.

### Produto
| Entrega | O que mudou para o usuário |
| --- | --- |
| `implementar-mensagens-privadas` | Caixa de entrada, conversas um a um, histórico paginado, rascunho preservado, reenvio sem duplicar, denúncia de mensagem. |
| `enviar-fotos-mensagens` | Uma foto por mensagem (até 5 MB), com legenda opcional; "📷 Foto" na caixa de entrada. |
| `bloquear-membros-menu-perfil` | Bloquear e desbloquear; menu da foto de perfil com Seguir, Bloquear e Mensagem. |
| `trocar-upload-por-camera-galeria` | Todos os uploads com "Tirar foto" e "Galeria". |
| `persistir-banner-perfil-cloudinary` e `hospedar-avatar-e-capas-manuais-cloudinary` | Foto, banner e capas manuais hospedados no Cloudinary e salvos de verdade. |
| `corrigir-imagens-feed-banner-perfil` e `fechar-editor-perfil-ao-salvar` | Imagens do feed e banner exibidos corretamente; editor de perfil fecha ao salvar. |
| `permitir-cadastro-manual-obras-admin` e `incluir-obras-manuais-na-busca` | Admin cadastra obras sem ID externo; elas aparecem na busca. |
| `publicar-documentos-legais-headers` | Páginas `/termos` e `/privacidade`; headers de segurança na Netlify. |
| `proteger-cadastro-login-cors` | Aceite obrigatório dos termos, trava de login após 5 falhas, CORS restrito. |
| `refinar-interface-visual-codeboxd` | Estilos consolidados (tipografia, cores, espaçamento, foco), mantendo a identidade preta e amarela. |

### Infraestrutura e operação
| Entrega | O que mudou |
| --- | --- |
| `preparar-deploy-netlify`, `configurar-fallback-rotas-netlify` | Frontend estático na Netlify, com fallback para rotas dinâmicas. |
| `hospedar-backend-render` | Backend Reflex no Render (Blueprint, sem Docker). |
| `reduzir-429-xano-producao` | Limitador de ritmo para o Xano, mais cache e uso da última cópia em caso de 429. |
| `otimizar-performance-app` | Medição no site publicado: feed, biblioteca, listas, perfil e comunidade dentro das metas; Home ainda lenta (resto foi para `otimizar-performance-pos-lancamento`). |
| `permitir-faixas-semver-frontend-reflex` | Instalação limpa validada com as versões exatas que o Reflex gera. |
| `limpar-dados-teste-producao` | Contas de teste suspensas e obras de teste removidas da produção. |
| `consolidar-base-limpeza`, `normalizar-base-projeto`, `reativar-pendencias-release`, `arquivar-changes-encerradas`, `consolidar-changes-pos-merge-banner`, `registrar-aceites-navegador` | Organização das branches, do OpenSpec e dos aceites. |
| `documentar-manual-uso-readme`, `atualizar-relatorio-agente` | README como manual de uso e relatório de passagem. |

### Correções de 18/12 após o teste do colaborador (`corrigir-testes-colaborador-deploy`, PR #68, ainda ativa)
- Mensagens entre quaisquer membros ativos, sem exigir seguir.
- Foto e banner salvos ao escolher e clicar em Salvar (sem o passo "Preparar").
- Log da recusa do Cloudinary no backend, sem credenciais. Causa dos uploads falhando no site: variáveis do Cloudinary no Render diferentes das do ambiente local (correção feita pelo dono no painel).
- Busca ordenada por relevância + popularidade (ex.: "Doomsday").

## 2. Pendências depois do lançamento

| Change ativa | Situação | O que falta |
| --- | --- | --- |
| `corrigir-testes-colaborador-deploy` | 7/10 | Conferir no site publicado: foto, banner, imagem no feed, listas e os cenários do colaborador. |
| `verificacoes-pos-lancamento` | 0/9 | Mensagens com muitas páginas e acessibilidade em 1440/390 px; denúncia de mensagem na fila do admin; câmera e galeria em celular real; seletores em 390 px; fechar diálogo de bloqueio ao trocar de página; foto de perfil antiga gravada como link de página; decidir o plano do Xano; ajuste do limitador (folga de 22 s) e leituras repetidas logo após o login. |
| `otimizar-performance-pos-lancamento` | 0/8 | Home ≤ 1,5 s / 0,8 s; picos isolados; medir telas de admin; cadastro e recuperação sob lentidão; paginação de biblioteca, listas e feed; jornada completa. |
| `registrar-pacote-publicacao-xano-cloudinary` | 10/11 | Testar a reivindicação de limpeza com uma imagem descartável antes de qualquer limpeza real (3.4). |
| `hospedar-imagens-publicacoes-cloudinary` | 14/19 | Aceites integrados com duas contas, navegador em 390/1440 px, revisão de cotas e aprovação de ativação. |
| `planejar-piloto-cloudinary-publicacoes` | 2/3 | Acompanhar o pacote acima. |

## 3. Próximos blocos planejados

1. **Auditoria de segurança.** Revisar permissões de cada endpoint do Xano contra [ESQUEMA_BANCO.md](ESQUEMA_BANCO.md), CORS, headers (tirar a CSP do modo relatório), dependências (`pip-audit`), tratamento de tokens e o plano de `docs/SEGURANCA.md`.
2. **SEO.** Hoje a raiz `/` do Netlify é um app de página única: títulos e descrições por página, `sitemap` (o plugin já está ligado em `rxconfig.py`), pré-visualização em redes sociais e fichas de obra indexáveis.
3. **Redesenho de design e UX.** Diagnóstico das telas em 1440 e 390 px, acessibilidade (foco, rótulos, contraste) e consistência visual, partindo de `refinar-interface-visual-codeboxd`.
4. **Documentação.** Manter estes documentos de produto em dia a cada change e reconciliar `openspec/PENDENCIAS.md`, cujo "Inventário vigente" ainda lista changes já arquivadas.
5. **Depois disso (sem change aberta):** notificações e mensagens em tempo real, exclusão e exportação de dados pelo próprio membro, papel de moderador com permissões reais.

## 4. Riscos

| Risco | Efeito | Mitigação atual / sugerida |
| --- | --- | --- |
| Limite do plano do Xano (~10 pedidos / 20 s) | Com mais usuários simultâneos, telas esperam ou mostram "Muitas solicitações" | Limitador e caches; decidir troca de plano (`verificacoes-pos-lancamento` 4.1) |
| Um único processo no Render | Não escala horizontalmente; reinício derruba sessões abertas | Aceitável no lançamento; escalar exige Redis e limitador compartilhado |
| Plano gratuito do Render hiberna | Primeira visita lenta | Plano pago ou monitor de disponibilidade |
| Variáveis do Cloudinary divergentes entre ambientes | Uploads falham sem aviso claro | Log da recusa adicionado em 18/12; conferir após cada troca de chave |
| Limpeza de imagens ainda não testada de ponta a ponta | Imagens antigas acumulam no Cloudinary | Tarefa 3.4 do pacote Xano/Cloudinary |
| Textos legais são modelo | Risco jurídico | Revisão por profissional |
| CSP só em modo relatório | Proteção parcial contra scripts injetados | Ativar na auditoria de segurança |
| Contratos do Xano publicados fora do Git | O Xano pode divergir de `xano/` | Publicar só com backup, prévia e leitura de volta |
| Specs principais atrasadas em relação ao código | Decisões erradas baseadas em spec antiga | Arquivar `corrigir-testes-colaborador-deploy` com sync dos deltas |

---
Fontes: `openspec/changes/archive/2026-12-17-*`, `2026-12-18-*` (proposal.md de cada uma), `openspec/changes/*/tasks.md` das changes ativas, `openspec/PENDENCIAS.md`, `docs/SEGURANCA.md`, `rxconfig.py`, `render.yaml`.
