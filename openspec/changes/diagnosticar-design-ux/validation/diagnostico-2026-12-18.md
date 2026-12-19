# Diagnóstico de design e UX do Codeboxd (18/12/2026)

Diagnóstico somente de leitura. Nenhum arquivo do app foi alterado.

**Como ler este documento.** Cada problema traz a **evidência** (um arquivo e linha do código, ou o nome de uma captura de tela), a **gravidade** e uma **sugestão**. Gravidades:

- **Alta**: atrapalha o uso, confunde o visitante ou passa imagem de site inacabado.
- **Média**: inconsistência visível ou barreira de acessibilidade com contorno.
- **Baixa**: acabamento.

**Origem da evidência.** "Visto no navegador" quer dizer que aparece numa captura do site publicado, feita como visitante. "Lido no código" quer dizer que a tela exige login e foi avaliada só pelo código-fonte (feed de membro, editor de perfil, mensagens e admin).

## Método

| Item | Como foi feito |
| --- | --- |
| Capturas | Playwright em Python (`.venv`), Chrome headless, larguras 1440 e 390 px, só como visitante e sem login. 31 carregamentos de página, com pausa de 4 s ou mais entre eles. Arquivos em `scratchpad/design-capturas/` (fora do Git). |
| Métricas no navegador | Um script na própria página mediu: rolagem horizontal, alvos de toque menores que 44 × 44 px, imagens sem `alt`, campos sem rótulo, botões sem nome acessível, fontes realmente aplicadas e combinações de tamanho e peso de fonte. Resultados em `metricas.json` e `metricas2.json`, na mesma pasta das capturas. |
| Inventário do CSS | Script que conta os valores distintos de `font-size`, `border-radius`, espaçamento e cor em `assets/codeboxd.css` e `assets/codeboxd-visual.css`. |
| Contraste | Fórmula de luminância relativa da WCAG 2.x, calculada em Python. Nos fundos com transparência ou gradiente, usei a cor sólida mais próxima; nesses casos o valor é aproximado. |
| Telas com login | Leitura de `Codeboxd_main/pages/*.py`, `Codeboxd_main/components/*.py` e dos dois arquivos CSS. |

## Medidas objetivas

| Medida | Valor hoje | Referência saudável |
| --- | --- | --- |
| Tamanhos de fonte distintos no CSS | **34** (incluindo 10,5 px e 14,5 px, mais 11 `clamp()` diferentes) | 7 a 9 |
| Pesos de fonte usados | 5 (600, 650, 700, 750, 800) | 3 |
| Raios de borda distintos | **24** (3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 28 e 30 px, além de 50% e 999 px) | 3 ou 4 |
| Valores de espaçamento distintos | **53** (inclui 5, 7, 9, 11, 13, 15, 17, 21, 23 e 35 px) | 8 a 10, numa escala de 4 px |
| Cores hexadecimais distintas | **243**, mais 75 `rgba()` diferentes | cerca de 15 tokens |
| Amarelos de marca diferentes | **7**: `#f5c810`, `#F5B300`, `#ffe057`, `#ffdc4e`, `#ffd83d`, `#e0a400` e `#c9a227` | 1 cor de marca e 1 de hover |
| Fonte declarada × fonte aplicada | O CSS declara Inter, mas **1.156 de 1.166** elementos de texto da Início usam a fonte do sistema do Radix (Segoe UI no Windows, SF no Mac, Roboto no Android). A Inter é baixada do Google Fonts nos pesos 400 a 800 e quase não é usada. | 1 família, a mesma em todo aparelho |
| Combinações de tamanho e peso numa só página | 17 na Início em 1440 e 19 em 390 | até 8 |
| Alvos de toque menores que 44 px (390 px) | Início 17, Comunidade 23, ficha da obra 24 | 0 nos controles principais |
| Rolagem horizontal indesejada em 390 px | nenhuma, em todas as páginas capturadas | nenhuma |
| Imagens sem `alt` | 0 | 0 |
| Campos sem rótulo | 0 | 0 |
| `!important` no CSS | 14 | 0 a 2 |

### Contraste dos pares de cor principais (WCAG AA: 4,5:1 para texto; 3:1 para ícones, bordas de campo e texto grande)

| Par | Razão | Resultado |
| --- | --- | --- |
| Texto principal `#f5f4ef` sobre o fundo `#0b0c0f` | 17,76:1 | passa |
| Amarelo `#f5c810` sobre o fundo `#0b0c0f` | 12,25:1 | passa |
| Texto `#11110d` sobre o botão amarelo | 11,85:1 | passa |
| Texto apagado `--cb-muted` `#a3a4ab` sobre a superfície `#111318` | 7,48:1 | passa |
| Texto sutil `--cb-subtle` `#797c85` sobre a superfície | 4,45:1 | **falha** por pouco |
| Placeholder `#777a83` sobre o campo `#0d0f13` | 4,47:1 | **falha** por pouco |
| Data do post `text-gray-500` (`#6b7280`) sobre o card | 3,84:1 | **falha** |
| Ajuda do campo de mensagem `#6f6c76` sobre `#18181b` (11 px) | 3,44:1 | **falha** |
| "/ 02" da recuperação de senha `#66656c` | 3,11:1 | **falha** |
| Rótulos do login `#7e7e7e` sobre o painel (aprox.) | 4,37:1 | **falha** |
| Subtítulo do login `#787878` (aprox.) | 4,02:1 | **falha** |
| Nota no rodapé do login `#595959` (11 px) | 2,91:1 | **falha** |
| "Atualizado em" do admin `#77757d` (11 px) | 4,31:1 | **falha** |
| Estrela vazia da nota `#545454` (ícone) | 2,45:1 | **falha** (mín. 3:1) |
| Borda dos campos, cerca de `#2f3136`, sobre o fundo do campo | 1,47:1 | **falha** (mín. 3:1): o campo quase some |
| Contorno de foco amarelo sobre o card | 11,64:1 | passa |
| Meta da mensagem própria `#c4b67a` sobre a bolha `#3b3416` | 6,11:1 | passa |

---

## 1. Resumo executivo: os 10 problemas mais importantes, em ordem de impacto

1. **A busca perde letras enquanto a pessoa digita** (Alta). Digitei "Duna" e o campo ficou com "ua", tanto em 1440 quanto em 390. O resultado buscado foi "Ua". O campo depende de uma ida e volta ao servidor a cada tecla (`value=S.search_term` + `on_change`, `Codeboxd_main/pages/social.py:256`). Capturas `d-16b-busca-duna-viewport.png` e `m-16b-busca-duna-viewport.png`. É o principal caminho de descoberta.
2. **A página 404 é uma tela branca, em inglês e sem saída** ("404: Page not found"). Captura `d-12-404.png`. Quebra a identidade escura e deixa o visitante sem rota de volta.
3. **"Denunciar" aparece como o botão mais chamativo da tela.** "Denunciar perfil" usa o botão amarelo principal e aparece até para visitantes (`social.py:575`, sem checar login; captura `d-06-perfil-publico.png`). "Denunciar obra" também usa o botão principal (`social.py:365`). A ação mais forte do perfil acaba sendo denunciar.
4. **A tipografia não é a que foi escolhida e muda de aparelho para aparelho.** A Inter é declarada e baixada, mas o tema do Radix aplica a fonte do sistema em quase todo o texto (medido: 1.156 de 1.166 elementos). Some-se a isso 34 tamanhos de fonte no CSS e 5 pesos, e não existe uma escala tipográfica de fato.
5. **Sete amarelos de marca diferentes.** `#f5c810` (variável `--yellow`) convive com `#F5B300` (Tailwind no login, cadastro, links, `login.py:28`, `account.py:44-54`) e com 5 tons de hover. O botão "Criar conta" do cadastro tem um amarelo mais alaranjado que o "Entrar" do login (`d-07-login.png` × `d-08-cadastro.png`).
6. **Telas de membro aparecem para visitantes como se fossem deles.** No feed, o visitante vê "+ Criar publicação" e "Ainda não há publicações no seu feed" (`d-13-feed-visitante.png`). A ficha oferece "Adicione às suas listas" com botões ativos (`d-17-ficha-obra.png`). O menu mostra "Perfil", que leva a `/conta`. Em 390 px, o mesmo `/feed` redireciona para o login (`m-13-feed-visitante.png`): o comportamento depende do tempo de carregamento.
7. **O perfil público carrega vazio, sem estado de erro.** `/perfil/7` mostrou só "@", sem nome, com contadores 0/0/0 e o botão de denúncia (`d-06-perfil-publico.png`, `m-06-perfil-publico.png`). Não há mensagem de "perfil não encontrado" nem de "não foi possível carregar".
8. **Campos de formulário quase invisíveis e textos de apoio com pouco contraste.** A borda dos campos tem contraste de 1,47:1 (mínimo 3:1). Rótulos e subtítulos do login, datas dos posts, ajuda do campo de mensagem e a nota do rodapé do login ficam abaixo de 4,5:1 (tabela acima). As estrelas vazias da nota ficam em 2,45:1.
9. **O selo "Built with Reflex" cobre o conteúdo.** Ele aparece fixo no canto em todas as páginas. Em 390 px, fica sobre o ícone de mostrar senha do login (`m-07-login.png`) e sobre cards (`m-16b-busca-duna-viewport.png`, `m-17-ficha-obra.png`). Em 1440 px, cobre o 4º card da Comunidade (`d-05-comunidade.png`).
10. **Cards do mesmo objeto com quatro desenhos diferentes, caixa dentro de caixa e textos desatualizados.** Uma obra aparece como `shelf-card` (trilho, sem borda), `media-card` (busca e recomendações, com borda e raio de 24 px), `activity-card` e `post-work-card`. As Listas públicas aninham três caixas com borda (`public-list-group` > `list-directory` > `list-row`, `d-04-listas.png`). E os textos das mensagens ainda dizem "quem você segue e te segue" e "alguém que vocês dois seguem" (`messages.py:61`, `:81`, `:242`), embora a regra tenha mudado no commit `6a5da76` para permitir conversa entre quaisquer membros.

---

## 2. Diagnóstico por tela

### 2.1 Estrutura comum (cabeçalho, menu, rodapé, carregamento)

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Para quem está logado, o cabeçalho mostra "Perfil" no menu e "Meu perfil" ao lado de "Sair". São dois links para o mesmo `/conta`. | `social.py:140-144` (lido no código) | Média | Manter um único acesso, de preferência o avatar com um menu (Perfil, Sair). |
| O visitante vê "Feed" e "Perfil" no menu e cai em telas vazias ou no login. | `d-13-feed-visitante.png`, `social.py:135-141` | Alta | Para visitantes: Início, Listas e Comunidade, mais "Entrar" e "Criar conta". |
| Em 390 px, o menu vira uma segunda linha com 4 links espalhados de ponta a ponta. A marca e o botão "Entrar" ocupam a primeira linha. Não há navegação fixa embaixo. | `m-15b-inicio-topo-viewport.png`, `codeboxd.css:398` | Média | Barra inferior fixa com 4 ícones e rótulos, alvos de 48 px (etapa R6). |
| O carregamento global é o texto solto "Carregando…" em âmbar, em cima do conteúdo. | `social.py:150` | Média | Esqueletos no formato do conteúdo; os trilhos da Início já têm (`shelf-skeleton`). |
| O rodapé usa "Codeboxd · Suas histórias, sua comunidade." e os links têm 20 px de altura (alvo pequeno no celular). | `social.py:153`, `metricas.json` (`small`) | Baixa | Aumentar a área clicável com padding vertical. |
| O título da página fica alinhado em 1328 px de largura, mas o feed é centralizado em 1100 px. As bordas esquerdas não se alinham. | `d-13-feed-visitante.png`, `codeboxd.css:305` | Baixa | Uma grade de largura única, com colunas internas. |
| Os títulos e subtítulos genéricos do `shell` ("Perfil / Histórias, conexões e experiências.") ocupam cerca de 130 px antes do conteúdo em todas as páginas. | `d-06-perfil-publico.png`, `social.py:147-148` | Média | Título só quando ele informa algo; no perfil, o próprio nome do membro já é o título. |
| `button:disabled { cursor: wait }` vale para qualquer botão desabilitado, mesmo quando nada está carregando. | `codeboxd.css:7` | Baixa | `not-allowed` para desabilitado; `wait` só com `aria-busy`. |
| Código morto: `.catalog-jump` é definido e depois escondido; há um bloco `rx.cond(False, …)` na Início. | `codeboxd.css:439-440`, `social.py:313` | Baixa | Remover na etapa de limpeza (R1). |

### 2.2 Início (descoberta)

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| A busca perde caracteres ao digitar (problema 1). | `d-16b-busca-duna-viewport.png`, `m-16b-busca-duna-viewport.png`, `social.py:256` | Alta | Campo não controlado (`default_value`) ou atualização com `debounce`, enviando o termo só no "Buscar". Confirmar manualmente num celular real. |
| A página é muito longa: 16 trilhos e cerca de 8.700 px em 1440 e 7.650 px em 390. Livros e animes ficam escondidos depois de 5 telas de filmes e séries. | `d-01-inicio.png`, `m-01-inicio.png` | Média | Voltar o atalho de categorias, hoje escondido (`.catalog-jump`), como abas fixas; limitar a 2 ou 3 trilhos por categoria, com "Ver tudo". |
| Rótulos em CAIXA ALTA espaçada ("HOJE NO SEU RADAR", "FILMES", "SÉRIES", "SEU REPERTÓRIO, DO SEU JEITO") repetidos acima de cada título. A skill frontend-design aponta isso como marca de página genérica. | `d-01b-inicio-foco-teclado.png`, `social.py:273`, `:298-311`, `codeboxd.css:35`, `:446` | Média | Tirar os rótulos; o ícone e o título da categoria bastam. |
| O destaque diz sempre "Conhecer este filme", mesmo que o item mude de tipo. Há dois textos de apoio ("HOJE NO SEU RADAR" + "Uma pausa. Uma grande história.") antes do título. | `social.py:273-278` | Baixa | Um CTA que dependa do tipo ("Ver detalhes"); remover uma das duas linhas. |
| Os filtros de categoria quebram em duas linhas em 390 px ("Livros" sozinho) e têm 38 px de altura. | `m-15b-inicio-topo-viewport.png`, `metricas.json` (`m-01-inicio`) | Média | Rolagem horizontal de uma linha só e altura mínima de 44 px. |
| Enquanto as capas carregam, os cards aparecem como blocos marrons lisos, sem brilho nem indicação de carregamento. Itens sem capa repetem a mesma arte de rolo de filme "CODEBOXD", inclusive para livros. | `d-01-inicio.png` (trilhos de livros), `d-16b-busca-duna-viewport.png`, `social.py:161-171` | Média | Placeholder por tipo (livro, série, anime) com título em tipografia, como uma lombada; esqueleto com brilho suave enquanto carrega. |
| O foco pelo teclado é visível (contorno amarelo) no menu. Ponto positivo a manter. | `d-01b-inicio-foco-teclado.png`, `codeboxd.css:8` | — | Manter. |

### 2.3 Resultados da busca

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Os resultados usam `media-card` (borda e raio de 24 px), diferente do card dos trilhos. São cards grandes, em 5 colunas: em 1440 só cabe uma fileira na tela. | `d-16b-busca-duna-viewport.png`, `codeboxd.css:41-42` | Média | Um card de obra único (ver seção 3); 6 colunas em 1440 e 2 em 390. |
| Sem termo, o título vira "Explorar catálogo" e a lista mistura animes, filmes e livros sem ordem clara. | `d-02-busca-duna.png` | Baixa | Mostrar filtros ativos e o total de resultados. |
| Não há estado vazio para busca sem resultados (o código não trata `search_results` vazio). | `social.py:281-283` | Média | Texto "Nada encontrado para 'X'" e sugestões (outra categoria, verificar a grafia). |

### 2.4 Ficha da obra

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Quando falta ano, sobra um ponto solto: "Livro ·", tanto no rótulo quanto em "Ficha da obra". | `d-17-ficha-obra.png`, `social.py:361`, `:367` | Média | Montar a linha de metadados só com os campos presentes. |
| Sem capa, um bloco vazio grande aparece com um ícone de claquete, inclusive para livros. Em 390 px, ele ocupa a primeira tela. | `d-17-ficha-obra.png`, `m-17-ficha-obra.png`, `social.py:178` (ícone padrão `clapperboard`) | Média | Ícone por tipo e, no celular, um placeholder menor. |
| O sombreado do destaque (`::before` a partir de 42%) cria uma faixa escura vertical cortando o fundo. | `d-17-ficha-obra.png`, `codeboxd.css:50` | Baixa | Gradiente contínuo da esquerda para a direita. |
| "Denunciar obra" usa o botão principal amarelo, logo abaixo do destaque (para membros). | `social.py:365` | Alta | Mover para um menu "⋯" ou link discreto no rodapé da ficha. |
| Visitantes veem "Adicione às suas listas" com botões ativos e "Abrir minhas listas →". | `d-17-ficha-obra.png`, `social.py:410-437` | Média | Para visitantes, um único convite: "Entre para salvar nas suas listas". |
| As meias estrelas têm 24 × 48 px (alvo estreito) e a estrela vazia tem contraste de 2,45:1. Há ainda um seletor duplicado ("Sua nota: Sem nota") e uma instrução. | `metricas2.json` (`d-17-ficha-obra`), `codeboxd.css:65-69` | Média | Estrelas de 44 px, com meia estrela por arraste ou toque duplo; contorno visível na estrela vazia; seletor só como alternativa acessível escondida. |
| "Nenhum servico de distribuicao foi informado para o Brasil." está sem acentos. | `social.py:376` | Baixa | "Nenhum serviço de streaming informado para o Brasil." |
| As recomendações usam um terceiro estilo de card (`media-card` dentro de `media-shelf`). | `d-17-ficha-obra.png`, `social.py:449-455` | Baixa | Card de obra único. |
| Mensagens de carregamento e erro aparecem como parágrafos soltos, sem estilo ("Carregando informações complementares…"). | `social.py:356-357`, `:411-412` | Baixa | Componentes padrão de aviso e de esqueleto. |

### 2.5 Listas públicas

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Três caixas com borda, uma dentro da outra (grupo do membro > diretório > linha). Em 390 px, sobram cerca de 240 px de largura para o nome da lista. | `d-04-listas.png`, `m-04-listas.png`, `codeboxd-visual.css:415-420`, `codeboxd.css:390` | Média | Um nível só: cabeçalho do membro sem caixa e linhas de lista separadas por divisores. |
| Quase todos os membros só têm as listas padrão ("Quero ver / ler", "Já assisti / li"), sem capas nem contagem. A página parece repetitiva e não dá vontade de abrir. | `d-04-listas.png` | Média | Card de lista com mosaico de 3 capas e "12 obras"; esconder listas padrão vazias (precisa de dados; ver R5). |
| O selo "Pública" aparece em todas as linhas de uma página que só mostra listas públicas. | `d-04-listas.png`, `social.py:781` | Baixa | Mostrar só em "Minhas listas". |
| Contas de teste e fixtures ("Usuário", "Perfil de teste", "Auth validation", "cbshared_… fixture") aparecem publicamente. Não é problema de design, mas afeta a primeira impressão. | `d-04-listas.png`, `d-05-comunidade.png` | Média | Fora do escopo visual: ocultar ou desativar contas de teste no ambiente publicado (exige change própria e cuidado com o registro em `codeboxd-contas-teste`). |

### 2.6 Comunidade

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Nomes longos sem espaço ("cbshared_74089c52e9bb") ultrapassam a borda do card em 1440 px. | `d-05-comunidade.png` | Média | `overflow-wrap: anywhere` e corte em 2 linhas no nome. |
| Cards com alturas diferentes, nome em 20 px e @ em amarelo (o amarelo deixa de indicar só ação). | `d-05-comunidade.png`, `social.py:499-501` | Média | Altura uniforme, bio limitada a 2 linhas, @ em cinza. |
| Um avatar sem imagem nem ícone de reserva (card "VT": espaço vazio). | `d-05-comunidade.png`; `metricas.json` (`broken: 1`) | Baixa | Reserva com iniciais do nome. |
| Os links de nome têm 28 px de altura (alvo pequeno no celular). | `metricas2.json` (`m-18-comunidade-v2`) | Baixa | Tornar o card inteiro clicável. |
| Não há busca nem filtro de membros; só "Mostrar mais". | `social.py:506-510` | Baixa | Campo de busca por nome (change futura de produto). |

### 2.7 Perfil (público e o próprio)

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| O perfil carrega vazio ("@" sem nome, contadores 0) sem nenhuma mensagem. | `d-06-perfil-publico.png`, `m-06-perfil-publico.png`, `social.py:545-552` | Alta | Estado de carregamento (esqueleto) e estados "Perfil não encontrado" e "Não foi possível carregar · Tentar de novo". |
| "Denunciar perfil" é o botão principal e aparece para visitantes. | `social.py:575` | Alta | Exigir login e mover para um menu "⋯" no cabeçalho do perfil. |
| O avatar de reserva é um círculo amarelo grande: compete com os CTAs. | `d-06-perfil-publico.png`, `codeboxd.css:386` | Baixa | Reserva neutra (superfície elevada + iniciais). |
| Estados vazios com borda tracejada, sem ação ("Nenhuma experiência registrada."). | `d-06-perfil-publico.png`, `social.py:582-588` | Média | No próprio perfil: "Avalie sua primeira obra" com botão; em perfil alheio: texto curto, sem caixa. |
| Editor de perfil (lido no código): o diálogo junta banner, avatar e formulário num só fluxo, com dois botões "Fechar" possíveis (o do formulário e o do `editor` genérico) e textos como "Manter banner atual" / "Remover banner atual" alternando no mesmo botão. | `social.py:514-543`, `:553-558` | Média | Separar em seções com prévia real do banner e do avatar; um botão "Cancelar" e um "Salvar perfil". |

### 2.8 Feed e posts (lido no código, exceto o estado de visitante)

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Visitante vê "+ Criar publicação" e a mensagem de feed vazio "no seu feed". | `d-13-feed-visitante.png`, `social.py:766-772` | Alta | Para visitantes, uma prévia de posts públicos ou um convite para entrar. |
| A miniatura da obra no post tem dois tamanhos que se contradizem: estilo inline de 36 × 48 e classe de 44 × 62. | `social.py:659-663`, `codeboxd.css:334` | Baixa | Um tamanho, só pelo CSS. |
| "Denunciar", "Editar" e "Excluir publicação" ficam sempre visíveis como botões no rodapé de cada post: muito peso visual repetido. | `social.py:687-690` | Média | Menu "⋯" no canto do post. |
| A data usa `text-gray-500` (3,84:1, falha AA). | `social.py:653` | Média | Token de texto sutil com pelo menos 4,5:1. |
| O curtir mostra a contagem com `margin-top:-8px`, colada no ícone; "Adicionar um comentário…" funciona como botão, mas parece texto. | `codeboxd.css:340-341`, `social.py:683-685` | Baixa | Contagem ao lado do ícone; o link de comentários com aparência de link. |
| Textos sem acento no criador de post: "Pesquisar filme, serie…", "Buscando no catalogo...", "Imagem da publicacao (opcional)", "Previa da imagem enviada", "Imagem atual da publicacao". | `social.py:601`, `:615`, `:621`, `:631`, `:637` | Média | Revisar a ortografia; padronizar reticências (…) em vez de "...". |
| O denunciar do post usa "Enviar report"; o das mensagens usa "Enviar denúncia". | `social.py:745`, `messages.py:130` | Baixa | "Enviar denúncia" em todos. |
| Os comentários têm botões "Editar / Excluir / Denunciar" com 5 px de padding (cerca de 26 px de altura). | `codeboxd.css:354` | Média | Altura mínima de 44 px no celular. |

### 2.9 Mensagens (lido no código)

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Textos desatualizados: "Conversas privadas com quem você segue e te segue." e "Abra o perfil de alguém que vocês dois seguem…". A regra atual permite conversa entre quaisquer membros (commit `6a5da76`). | `messages.py:61`, `:81`, `:242` | Alta | "Conversas privadas com outros membros." e "Abra o perfil de alguém e toque em 'Enviar mensagem'." |
| A altura da área é `calc(100vh - 250px)`, e o título e o subtítulo do `shell` ficam acima. No celular (`100dvh - 300px`), o campo de digitação pode ficar abaixo da dobra. | `codeboxd.css:507`, `:574` | Média | Tela de conversa sem o título do shell, ocupando a altura útil; campo fixo embaixo. |
| "Denunciar" na bolha só aparece no hover (`opacity:0`). No teclado aparece com foco, mas não é descoberto em tablets com mouse. | `codeboxd.css:554-557` | Baixa | Menu "⋯" na bolha ou toque longo. |
| Botões de 38 px (voltar e atualizar) e "remover anexo" com 28 px. | `codeboxd.css:530`, `:536`, `:624` | Média | 44 px. |
| A ajuda "Enter envia · Shift+Enter quebra a linha" tem contraste de 3,44:1 e é escondida no celular. | `codeboxd.css:567`, `:580` | Baixa | Cor sutil com 4,5:1. |
| Pontos positivos: estrutura de app de conversa, bolhas com cantos assimétricos, `overflow-anchor`, `aria-label` nos ícones e respeito a `prefers-reduced-motion`. | `codeboxd.css:505-581`, `messages.py` | — | Manter e só alinhar aos tokens. |

### 2.10 Entrar, cadastro e recuperação de senha

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| As três telas de acesso têm três visuais diferentes: o login tem fundo com gradiente, painel com degradê e logo todo amarelo; o cadastro tem fundo preto puro (`bg-black`), logo branco e amarelo, e amarelo `#F5B300`; a recuperação tem cabeçalho próprio, "01 / 02" e botão "← Voltar". | `d-07-login.png`, `d-08-cadastro.png`, `d-09-recuperar-senha.png` | Média | Um único layout de acesso com o mesmo fundo, painel, logo, campos e botão. |
| No celular, o formulário de login começa só em cerca de 525 px: título, texto e mascote ocupam a primeira tela. | `m-07-login.png` | Média | No celular, formulário primeiro e mascote menor ou depois. |
| Os checkboxes do cadastro são nativos (brancos, 13 px) e os do login são customizados (15 px). | `d-08-cadastro.png`, `account.py:40-47`, `login.py:61-87` | Média | Um checkbox padrão de pelo menos 20 px, com área de toque de 44 px. |
| A marca aparece escrita de dois jeitos: "CodeBoxd" (login: título, subtítulo) e "Codeboxd" (resto do site). | `login.py:150`, `:166` | Média | "Codeboxd" em todo lugar. |
| O link "Acesso administrativo" fica exposto no login público. | `d-07-login.png`, `login.py:202` | Baixa | Remover do login de membros; o admin acessa `/admin/login` direto. |
| Textos de apoio do login com contraste insuficiente (rótulos 4,37:1, subtítulo 4,02:1, nota do rodapé 2,91:1). | `login.py:156`, `:166`, `:171`, `:230` | Média | Tokens de texto apagado com 4,5:1 ou mais. |
| "Criar conta", "Esqueci minha senha" e "Acesso administrativo" têm 16 a 17 px de altura. | `metricas.json` (`m-07-login`) | Média | Links com área de 44 px. |
| `CUSTOM_CSS` do login redefine `body` com fundo `#000000`, e `TAILWIND_CONFIG_JS` define cores que não são carregadas com o Tailwind v4. | `login.py:18-87`, `rxconfig.py` | Baixa | Remover na limpeza de base (R1); centralizar em tokens. |
| Ponto positivo: a recuperação de senha tem hierarquia clara, um passo por vez e mensagens de sucesso e erro. | `d-09-recuperar-senha.png`, `codeboxd.css:88-131` | — | Usar como modelo do layout de acesso; trocar o "01 / 02" (3,11:1) por um texto acessível "Etapa 1 de 2". |

### 2.11 Termos e Privacidade

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Boa leitura: coluna de cerca de 760 px, títulos numerados (aqui a numeração faz sentido, porque é uma sequência) e boa altura de linha. | `d-10-termos.png`, `d-11-privacidade.png` | — | Manter. |
| O aviso "Modelo sujeito a revisão." fica em destaque no topo da página publicada. | `d-10-termos.png`, `legal.py:158-159` | Média | Decisão de conteúdo (jurídica): remover quando o texto for revisado. |
| O subtítulo usa `text-gray-400` (cinza azulado do Tailwind) num site de paleta quente e escura. | `legal.py:157` | Baixa | Token de texto apagado. |
| Não há sumário com âncoras nas 12 seções. | `legal.py` | Baixa | Índice lateral em 1440 px. |

### 2.12 Página 404

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Fundo branco, texto em inglês, sem cabeçalho e sem link. | `d-12-404.png`, `m-12-404.png` | Alta | Página própria no visual do site, com o mascote, "Esta página não existe" e os botões "Ir para o início" e "Buscar uma obra". |

### 2.13 Administração (lido no código)

| Problema | Evidência | Gravidade | Sugestão |
| --- | --- | --- | --- |
| Muitos rótulos em CAIXA ALTA de 10 a 11 px ("admin-page-eyebrow", "admin-sidebar-label"). | `codeboxd.css:151`, `:192`, `:198` | Baixa | Rótulos em caixa normal, de 12 px ou mais. |
| Botões de linha com 36 px de altura (desativar, editar, paginação). | `codeboxd.css:249`, `:253`, `:272`, `:288` | Baixa | 40 px no desktop e 44 px no celular. |
| "Atualizado em" com 4,31:1. | `codeboxd.css:201` | Baixa | Token de texto sutil. |
| A estrutura (barra lateral, métricas, listas) é coerente e já usa tokens `--cb-*`. | `codeboxd-visual.css:427-502` | — | Manter; aplicar os novos tokens por último. |

---

## 3. Proposta de direção visual

### 3.1 Assunto, público e função

- **Assunto**: um diário social de histórias (filmes, séries, animes e livros). O que caracteriza esse mundo: **cartazes e capas**, a **sala escura de cinema** e a **lombada do livro na estante**.
- **Público**: pessoas que consomem histórias e querem registrar e mostrar o que viram e leram. Uso frequente no celular.
- **Função principal da interface**: deixar as **capas** serem o centro, com a interface recuando para o segundo plano, como a sala escura recua para o filme aparecer.

### 3.2 Revisão contra os padrões genéricos (pedido da skill)

A identidade preto e amarelo com mascote foi preservada por decisão anterior (`modernizar-ui-ux-codeboxd`). Preto com um único amarelo vivo é muito próximo do padrão genérico nº 2 apontado pela skill ("fundo quase preto com um único acento vivo"). Por isso, a proposta **mantém o amarelo da marca**, mas muda o que está em volta:

- **Antes (genérico)**: preto azulado frio (`#0b0c0f`, `#111318`), cinzas azulados (`#a3a4ab`), rótulos em CAIXA ALTA espaçada, metadados com " · ", cards todos iguais com sombra cinza e o mesmo raio grande em tudo.
- **Depois (específico deste assunto)**: **carvão quente de sala de cinema** (marrom quase preto), texto cor de **tela de projeção** (branco levemente quente), amarelo como a **luz da lanterninha** (só em ação e foco), **capas com cantos quase retos** (como um cartaz ou livro de verdade) e tipografia com **largura variável**, condensada nos títulos, como letreiros e créditos de cartaz.
- **Retirado**: rótulos em caixa alta acima dos títulos, `→` no fim dos links, sombra em todo card e gradientes decorativos.

### 3.3 Tokens

**Cores (6 base + 3 de estado):**

| Token | Hex | Papel | Contraste medido |
| --- | --- | --- | --- |
| `--cb-sala` | `#121110` | Fundo da página | — |
| `--cb-poltrona` | `#1C1A17` | Superfície (cards, painéis) | — |
| `--cb-poltrona-alta` | `#26231F` | Superfície elevada (menus, diálogos, hover) | — |
| `--cb-tela` | `#F3EFE6` | Texto principal | 16,44:1 sobre a sala |
| `--cb-legenda` | `#B3AC9F` | Texto secundário | 7,70:1 sobre a poltrona |
| `--cb-credito` | `#968F82` | Texto sutil (datas, metadados) | 5,41:1 sobre a poltrona |
| `--cb-lanterninha` | `#F5C810` | Marca: ações principais, foco, seleção | 10,87:1 sobre a poltrona; texto `#14120E` sobre ela: 11,72:1 |
| `--cb-contorno` | `#6E675C` | Borda de campo e controle | 3,11:1 sobre a poltrona (não-texto) |
| `--cb-divisor` | `#2E2B26` | Divisores e bordas decorativas | só decorativa |
| `--cb-alerta` | `#F06A5F` | Erro, perigo, curtido | 6,23:1 sobre a sala |

Regras: o amarelo aparece **só** em ações, foco e seleção (o @ dos membros e os rótulos deixam de ser amarelos). Um só hover de marca: `#FFD84A`. Os 7 amarelos atuais passam a 2 (marca e hover).

**Tipografia:**

- **Uma família com eixo de largura: Archivo** (variável, larguras de 62 a 125 e pesos de 100 a 900, licença OFL), **hospedada no próprio site** (`assets/`, woff2 com subconjunto latino). Isso elimina a ida ao Google Fonts e permite sobrepor a fonte do tema Radix.
  - Títulos: Archivo **condensada** (`font-stretch: 75%`), peso 800, entrelinha 1,05, letreiro de cartaz.
  - Texto e interface: Archivo em largura normal, pesos 400 e 600.
  - Números (notas, contadores): `font-variant-numeric: tabular-nums`.
- **Escala (razão 1,25, base 16)**: 12 · 14 · 16 · 20 · 25 · 31 · 39 · 49 px. São 8 tamanhos contra 34 hoje. Pesos: 400, 600 e 800 (contra 5 hoje).
- Linhas de texto corrido com no máximo 70 caracteres; caixa normal em rótulos (sem caixa alta espaçada).

**Espaçamento (escala de 4 px):** `--cb-1: 4px` · `--cb-2: 8px` · `--cb-3: 12px` · `--cb-4: 16px` · `--cb-6: 24px` · `--cb-8: 32px` · `--cb-12: 48px` · `--cb-16: 64px`. São 8 valores contra 53 hoje.

**Raios (3 contra 24 hoje):** `--cb-raio-capa: 4px` (capas e miniaturas, como objeto físico) · `--cb-raio-controle: 10px` (campos, botões, cards, diálogos) · `--cb-raio-pilula: 999px` (filtros, avatares, selos).

**Alvos e foco:** altura mínima de 44 px para tudo que é tocável; foco com `outline: 2px solid var(--cb-lanterninha); outline-offset: 3px` em todos os componentes.

**Movimento:** um único momento, a capa que sobe levemente no hover ou no foco. Transições de 150 ms e nada animado sem ação da pessoa; `prefers-reduced-motion` respeitado.

### 3.4 Padrão de cards

```
Obra (único: trilho, busca, recomendações, listas)
┌────────┐
│        │  capa 2:3, raio 4 px, sem caixa em volta
│  capa  │  hover/foco: contorno amarelo de 2 px
│        │  sem capa: placeholder por tipo com o título
└────────┘  em tipografia (como lombada)
Título em 14/600, até 2 linhas
Filme, 2026   ← 12/400, cor --cb-credito, só campos presentes

Post
┌──────────────────────────────────────┐ superfície poltrona, borda divisor,
│ (av) Nome            há 2 h      ⋯   │ raio 10, padding 16, sem sombra
│ texto (máx. 70 caracteres por linha) │ ⋯ = Editar / Excluir / Denunciar
│ [imagem opcional, raio 4]            │
│ ┌──┐ Obra associada                  │ miniatura 44×66
│ └──┘                                 │
│ ♥ 12   💬 3                          │ ícones de 44 px, contagem ao lado
└──────────────────────────────────────┘

Lista                                 Membro
┌───┬───┬───┐                         (av 48) Nome (16/600, até 2 linhas)
│ c │ c │ c │ mosaico de 3 capas              @usuario (14, --cb-legenda)
└───┴───┴───┘                                 bio em até 2 linhas
Nome da lista · 12 obras              card inteiro clicável, altura fixa
de Fulano

Mensagem: manter a bolha atual, só trocando as cores pelos tokens.
```

Princípios: **a capa é a peça principal; o resto é discreto**. Um só ponto de ousadia: os títulos condensados em letreiro. Hierarquia de botões em 3 níveis: **principal** (amarelo, um por tela), **secundário** (contorno) e **discreto** (texto). Ações destrutivas ou de denúncia nunca usam o botão principal: ficam num menu "⋯", em cor de alerta.

---

## 4. Plano de redesenho em etapas pequenas (aguardando aprovação)

Cada etapa é uma **change futura separada**, com PR próprio, capturas de antes e depois em 1440 e 390, `reflex compile` e a sua aprovação antes do merge. Nenhuma foi iniciada.

| Etapa | Change sugerida | Escopo | Risco |
| --- | --- | --- | --- |
| R0 | `corrigir-ux-urgente-publico` | Busca sem perda de letras; página 404 própria; "Denunciar" fora do botão principal e escondido de visitantes; textos das mensagens atualizados; acentos e "Enviar denúncia"; esconder o selo "Built with Reflex" (verificar a opção no Reflex 0.9). | Baixo a médio: a busca mexe em estado e evento; precisa de teste manual num celular real. |
| R1 | `criar-tokens-design` | Tokens da seção 3 num arquivo só; fonte Archivo hospedada; sobrepor a fonte do Radix; unificar os 7 amarelos; remover `TAILWIND_CONFIG_JS`, o `CUSTOM_CSS` do `body` e o código morto. Sem mudar layouts. | Médio: muda a aparência de todas as telas de uma vez (fonte e cores); comparar capturas tela a tela. |
| R2 | `unificar-componentes-base` | Botões (3 níveis + perigo), campos, checkbox, avisos (sucesso, erro, info), esqueleto, estado vazio com ação, menu "⋯" e alvos de 44 px. Página interna `/design` só para admin. | Médio: muitas classes trocadas; risco de regressão de estilo. |
| R3 | `redesenhar-cards-obra` | Card de obra único (trilho, busca, recomendações, listas) e placeholders por tipo; ficha da obra com metadados limpos e estrelas de 44 px. | Médio: toca a Início, que tem meta de performance (não pode piorar). |
| R4 | `redesenhar-acesso` | Login, cadastro e recuperação num layout único; formulário primeiro no celular; "Codeboxd" padronizado; sem link de admin no login público. | Baixo: telas isoladas, mas críticas; testar o fluxo completo. |
| R5 | `redesenhar-social` | Perfil (estados de carregamento e erro, menu "⋯"), comunidade (cards uniformes), listas (um nível, mosaico de capas e contagem), feed (estado de visitante, menu "⋯" no post). | Médio a alto: o mosaico e a contagem das listas podem exigir dados novos do Xano (avaliar antes; sem mudar contrato sem aprovação). |
| R6 | `navegacao-mobile` | Menu por tipo de visitante, barra inferior fixa no celular, avatar com menu no lugar de "Perfil" + "Meu perfil", Início com abas de categoria e menos trilhos. | Médio: muda a navegação que os membros já conhecem. |
| R7 | `alinhar-mensagens-admin` | Mensagens e admin com os novos tokens; altura útil da conversa no celular; alvos de 44 px. | Baixo. |
| R8 | `auditar-acessibilidade` | Nova medição: contraste AA em todos os pares, navegação só por teclado, leitor de tela nas telas principais e repetição deste diagnóstico. | Baixo. |

Ordem recomendada: R0 → R1 → R2 → R3 → R4 → R5 → R6 → R7 → R8. A R0 pode sair antes das outras porque corrige defeitos visíveis sem depender dos tokens.

Fora do design, mas registrado: ocultar contas de teste e fixtures no ambiente publicado e revisar o aviso "Modelo sujeito a revisão." dos textos legais. Cada um exige uma change própria.

## Limitações

- **Telas com login não foram capturadas** (feed de membro, editor de perfil, mensagens e admin): avaliadas só pelo código. Hover, foco e diálogos dessas telas não foram vistos renderizados.
- **A perda de letras na busca** foi reproduzida 2 vezes de 2 (1440 e 390) com digitação automatizada a 120 ms por tecla, e numa terceira tentativa com preenchimento instantâneo, que zerou o campo. Falta confirmar à mão num celular real.
- O **perfil vazio** (`/perfil/7`) pode ser um perfil sem dados públicos, e não uma falha de carregamento; em qualquer caso falta o estado de erro ou de "não encontrado".
- As **capas carregam com `loading="lazy"`**: nas capturas de página inteira, muitas aparecem como blocos vazios. As capturas `*-viewport.png` mostram o estado real depois do carregamento. A contagem de "imagens quebradas" do script não é confiável por isso e não foi usada como evidência.
- **Contraste sobre gradientes e transparências** foi calculado com a cor sólida mais próxima (marcado como "aprox.").
- O selo "Built with Reflex" vem do Reflex; a forma de escondê-lo deve ser confirmada na documentação do Reflex 0.9 antes da R0.
- Não rodei testes automatizados (pouca memória) nem Docker; não houve alteração de código.
