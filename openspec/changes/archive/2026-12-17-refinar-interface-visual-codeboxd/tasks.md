# Tasks

## 1. Preparação e base visual

- [x] 1.1 Antes de editar telas compartilhadas, executar git fetch, conferir o estado da branch atual e verificar se a branch/ref mais recente do trabalho de imagens alterou Codeboxd_main/pages/social.py, Codeboxd_main/pages/admin.py, Codeboxd_main/pages/login.py ou o CSS compartilhado; registrar refs/arquivos conferidos e pausar para alinhamento se houver conflito. Evidência (30/11/2026): branch task/design-interface-visual-20261130; ref disponível origin/task/cloudinary-limites-20261111 está 27 commits atrás e 0 à frente de origin/develop; comparação dos quatro arquivos não reportou diferenças. Nenhuma ref remota mais recente de trabalho de imagens apareceu no fetch.
- [x] 1.2 Registrar baseline visual das telas e dimensões 1440px/390px; verificar no cabeçalho compartilhado a ordem de assets/codeboxd.css, estilos do login e assets/catalog-rail-drag.js, e anexar evidência à change sem alterar código nesta etapa. Evidência (30/11/2026): capturas de login, Home e demonstração administrativa em 1440×900 e 390×844; todas responderam HTTP 200, sem erros JavaScript. Login e Home não tinham overflow; a demo administrativa em 390px tinha 10px de overflow inicial. O cabeçalho carregou /codeboxd.css, /catalog-rail-drag.js, links Inter e CSS inline do login. Detalhes em validation/baseline-20261130/baseline.md. Xano em loopback fechado, estado em memória e Cloudinary desativado.
- [x] 1.3 Criar assets/codeboxd-visual.css com tokens e estilos-base coerentes com a identidade existente, carregá-lo após os estilos atuais em Codeboxd_main/pages/login.py e confirmar com reflex compile --dry que o cabeçalho continua incluindo o script do carrossel. Evidência: camada CSS carregada nas telas; compilação .venv concluída; roteiro do carrossel registrado em validation/visual-20261130/catalog-rail-drag.json.

## 2. Home e catálogo

- [x] 2.1 Refinar hierarquia, espaçamento, controles e responsividade da Home/catálogo usando a nova folha e o mínimo de classes de apresentação; conferir no navegador em 1440px/390px e registrar capturas/observações nesta change. Evidência: Home, login/cadastro e administração em validation/visual-20261130; sem overflow nas duas larguras e overflow inicial da demo administrativa corrigido.
- [x] 2.2 Validar imagens presentes, ausentes e quebradas em cenários controlados e executar o roteiro completo de arraste das prateleiras do usuário; confirmar clique, drag, scroll vertical, toque/trackpad, teclado, carregamento incremental, trilho sem overflow e interações únicas após recarga, registrando resultado sem marcar aceite manual inexistente. Evidência: URLs vazias em validation/profile-fallback-20261130; URLs quebradas e imagem válida em validation/profile-broken-final-20261130 e validation/profile-present-mixed-20261130; todos os cenários do trilho passaram em validation/visual-20261130/catalog-rail-drag.json. A validação foi feita em fixtures locais.

## 3. Feed, perfil e listas

- [x] 3.1 Refinar a apresentação de feed, perfil, comunidade e listas sem alterar helpers, origem das URLs, fallback ou regras de avatar/capa; comparar os casos de imagem controlados em navegador desktop/celular e anexar evidência. Evidência: capturas desktop/celular em validation/visual-20261130; perfil com imagem válida e fallbacks em validation/profile-present-mixed-20261130 e validation/profile-broken-final-20261130. Os helpers e as páginas compartilhadas não foram editados; apenas CSS de apresentação.
- [x] 3.2 Executar os testes locais pertinentes às telas sociais e conferir no navegador que navegar, abrir detalhes, interagir com publicações e usar listas mantém o comportamento anterior; registrar comandos e resultados, mantendo pendente qualquer verificação sem evidência. Evidência: execução do fixture tools.feed_lists_browser com Python de .venv; 8/8 cenários passaram em 1440px e 390px, sem erros JavaScript ou overflow. Resultado em validation/social-acceptance-elevated-20261130/result.json.

## 4. Conta e administração

- [x] 4.1 Refinar visualmente cadastro/recuperação e páginas administrativas dentro do escopo de apresentação; validar responsividade e registrar evidências sem alterar dados reais ou contratos Xano. Evidência: cadastro, redefinição de senha, login administrativo e demo administrativa em validation/visual-20261130, 1440px/390px.
- [x] 4.2 Verificar no navegador, com dados locais/sintéticos seguros, que editar, excluir, cadastro manual e reports continuam funcionais; executar testes locais pertinentes e registrar separadamente cenários não acessíveis ou não executados. Evidência: usuários e reports em validation/admin-acceptance-20261130; edição, cancelamento/confirmação de exclusão e cadastro manual sem upload em validation/admin-catalog-actions-verified3-20261130, nos dois tamanhos. A carga de catálogo de Livros com enriquecimento externo ficou limitada pelo ambiente sem provedor; a ação CRUD foi coberta em Filmes. Tudo usou fixture em memória.

## 5. Integração e fechamento local

- [x] 5.1 Executar reflex compile --dry e os testes relevantes para todos os lotes, revisar o diff para confirmar que state/, upload/Cloudinary, contratos/endpoints Xano, lógica/fallback de imagens e assets/catalog-rail-drag.js não foram alterados; registrar resultados e limitações. Evidência: compilação .venv bem-sucedida; resultados em validation/visual-20261130/results.md. Diff final revisado: alterações de implementação limitadas a Codeboxd_main/pages/login.py e assets/codeboxd-visual.css; nenhum arquivo reservado foi alterado.
- [x] 5.2 Fazer aceite manual de todas as telas afetadas em 1440px e 390px e atualizar evidências/tarefas desta change; validar a change com openspec validate refinar-interface-visual-codeboxd --type change, mantendo abertas tarefas sem validação real. Evidência parcial: openspec validate refinar-interface-visual-codeboxd --type change passou; skip_specs aceitou zero deltas. Capturas e automação estão anexadas, mas o aceite manual final permanece pendente.
### Aceite em navegador — 17/12/2026

- App local em produção (porta 3030) sobre `origin/main` `04c5595`, com Chrome controlado por Playwright. As sessões de usuário e de admin são reais; os logins foram feitos pelo usuário.
- 34 capturas de página inteira (17 rotas × 1440px e 390px), com rolagem antes de capturar para carregar as imagens lazy:
  - deslogado: `/login`, `/cadastro`, `/redefinir-senha`, `/admin/login` e `/`;
  - usuário: `/`, `/feed`, `/listas`, `/biblioteca`, `/comunidade`, `/conta` e `/obra/279`;
  - admin: `/admin`, `/admin/users`, os quatro catálogos, `/admin/reports` e `/admin/demo`.
- Resultado: zero imagens quebradas, nenhuma rolagem horizontal e nenhum erro de console de aplicação. O único erro é o 404 do documento em rotas dinâmicas, registrado em `PENDENCIAS.md`. Imagens pendentes só nos carrosséis horizontais da Home e, no 1440px, em capas lentas da Open Library.
- Inspeção visual dos screenshots de login, cadastro, feed, Home, perfil e admin (usuários) em 390px: hierarquia, foco amarelo, cards e barra de abas do admin consistentes; no cadastro em 390px o mascote fica oculto e o formulário vem primeiro.
- Os screenshots ficaram fora do repositório porque mostram dados reais de contas.
