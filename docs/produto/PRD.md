# PRD — Documento de requisitos de produto

Atualizado em 18/12/2026. Site: https://codeboxds.netlify.app

## 1. Problema

Quem acompanha filmes, séries, animes e livros costuma espalhar o que viu e o que quer ver entre vários apps: um para filmes, outro para animes, outro para leituras, e redes sociais genéricas para conversar. Não há um lugar único, em português, para guardar a própria "estante" de todas essas mídias e trocar opiniões com outras pessoas sobre elas.

## 2. Público

- **Membro:** pessoa que quer registrar o que viu ou leu, dar nota, montar listas e conversar com outras pessoas sobre essas obras. Público brasileiro (interface e descrições em português).
- **Visitante:** quem chega sem conta e quer explorar o catálogo antes de se cadastrar.
- **Administrador:** a equipe do projeto, que cuida de usuários, do catálogo manual e das denúncias.

## 3. Proposta de valor

Um só lugar para descobrir, registrar e discutir filmes, séries, animes e livros, com catálogo vindo de fontes conhecidas (TMDB, Kitsu, Open Library), descrições traduzidas para o português e uma camada social simples: feed, comentários, seguir e mensagens privadas.

## 4. Funcionalidades atuais

O que está abaixo existe no código do `main` em 18/12/2026.

### 4.1 Descoberta e busca
- Página inicial (`/`) com destaques e trilhos por tipo: filmes em cartaz, bem avaliados e próximos (TMDB), séries bem avaliadas (TMDB), animes bem avaliados, populares e recentes (Kitsu) e várias seleções de livros (Open Library). Os trilhos carregam mais itens sob demanda.
- Navegação por categoria (filme, série, anime, livro).
- Busca única que consulta os provedores e também as obras já salvas no catálogo do Codeboxd, incluindo as cadastradas manualmente pelo admin.
- Ordenação por relevância desde 18/12/2026: soma o quanto o título casa com o termo e a popularidade informada pela fonte (TMDB: popularidade + votos/100; Kitsu: usuários/100; Open Library: edições × 2). Títulos que não contêm o termo ficam fora.

### 4.2 Ficha da obra e avaliação
- Ficha (`/obra/<id>` para obras salvas; `/obra` para obras abertas direto do provedor) com capa, ano, descrição, trailer do YouTube quando a fonte informa e onde assistir no Brasil (TMDB, assinatura, aluguel e compra).
- Descrições de animes e livros podem ser traduzidas para o português pelo DeepL, no servidor.
- O membro registra status (Quero ver/ler, Em andamento, Concluído, Abandonado), nota de 0 a 5 em meios pontos, resenha (até 10.000 caracteres) e marcação de spoiler.
- O visitante pode escolher uma nota; ela fica guardada só no navegador e é recuperada depois do login.
- A ficha mostra resenhas da comunidade e recomendações.

### 4.3 Biblioteca
- `/biblioteca` reúne as obras com interação do membro (status, nota e resenha), carregadas aos poucos com "mostrar mais". Não há filtro por status.

### 4.4 Listas
- Cada membro tem duas listas padrão: "Quero ver / ler" e "Já assisti / li". Adicionar uma obra a uma delas atualiza o status correspondente.
- Listas próprias com título, descrição e opção pública ou privada; adicionar e remover obras, buscar obras dentro da lista.
- Listas públicas de outros membros podem ser exploradas e pesquisadas.

### 4.5 Feed e publicações
- `/feed` mostra as publicações do próprio membro e de quem ele segue.
- Publicação com texto (até 5.000 caracteres), obra relacionada opcional, aviso de spoiler e uma imagem opcional (PNG, JPG, WEBP ou GIF, até 5 MB), hospedada no Cloudinary.
- O autor edita e exclui as próprias publicações; ao trocar ou remover a imagem, a antiga entra numa fila de limpeza.

### 4.6 Comentários e curtidas
- Comentários (até 2.000 caracteres) em publicações; o autor edita e exclui os seus.
- Curtir e descurtir publicações, com contagem.

### 4.7 Perfil
- Perfil público em `/perfil/<id>` e o próprio em `/conta`, com nome de exibição, nome de usuário, bio, foto e banner.
- Foto e banner são escolhidos por "Tirar foto" (câmera no celular) ou "Galeria" e enviados ao Cloudinary ao salvar. É possível remover a foto e o banner atuais.
- O perfil mostra resenhas, seguidores e seguidos.

### 4.8 Comunidade e seguir
- `/comunidade` lista membros e sugestões de pessoas. O endpoint `GET /profiles` aceita busca por nome ou usuário, mas a tela ainda não oferece campo de busca.
- Seguir e deixar de seguir pelo menu da foto de perfil (feed, comunidade, perfil, conversa).

### 4.9 Mensagens privadas
- Caixa de entrada (`/mensagens`) e conversas um a um (`/mensagens/<id>`).
- **Qualquer membro ativo pode conversar com qualquer outro membro ativo** (decisão do usuário em 18/12/2026). Não é preciso seguir, e o destinatário não precisa estar online: a mensagem fica salva e ele lê quando entrar.
- Texto até 2.000 caracteres, ou uma foto por mensagem (até 5 MB) com legenda opcional.
- Histórico paginado, rascunho preservado quando o envio falha e reenvio sem duplicar.
- Não há tempo real nem notificações: a conversa é atualizada ao abrir ou pelo botão de atualizar.

### 4.10 Bloqueio
- Bloquear pede confirmação. Bloquear desfaz o seguir nos dois sentidos; enquanto durar, nenhum dos dois segue o outro, abre conversa ou envia mensagem. A conversa some da caixa de entrada de quem bloqueou; o histórico não é apagado.
- Desbloquear não restaura o seguir.

### 4.11 Denúncia
- O membro denuncia publicação, comentário, perfil, obra, resenha ou mensagem, com motivo (spam, assédio, conteúdo impróprio, outro) e descrição opcional. O servidor guarda uma cópia do conteúdo denunciado.

### 4.12 Administração
- Área em `/admin`, só para contas com papel `admin`: painel com números gerais, usuários (buscar, ver detalhes, desativar e reativar com motivo), catálogo por tipo (importar de provedor, cadastrar obra manual com capa no Cloudinary, editar, excluir quando não há uso) e denúncias (analisar, decidir e, para publicação, comentário, resenha ou obra, remover ou ocultar o conteúdo).
- As ações administrativas sensíveis ficam registradas em `event_log`.

### 4.13 Conta, termos e privacidade
- Cadastro com nome, nome de usuário, e-mail, senha (8+ caracteres com letra e número) e aceite obrigatório dos Termos de Uso e da Política de Privacidade (versão `2026-12-18`, gravada com data e hora).
- Login com "lembrar de mim"; 5 falhas seguidas bloqueiam o login da conta por 15 minutos.
- Recuperação de senha por código de 6 dígitos enviado por e-mail (SendGrid), válido por 15 minutos, com até 5 tentativas.
- Páginas `/termos` e `/privacidade`. Os textos são modelo para revisão humana, não aconselhamento jurídico.

## 5. Fora do escopo (não existe hoje)

- Notificações (e-mail, push ou dentro do app) e mensagens em tempo real.
- Conversas em grupo; mais de uma foto por mensagem ou por publicação; vídeos.
- Excluir a própria conta ou exportar os dados pelo app (a Política indica um canal de contato para isso).
- Login com Google ou outras redes; verificação de e-mail no cadastro.
- Jogos como tipo de obra (só existe na tabela legada `titulos`, que o app não usa).
- Papel de moderador com permissões próprias: o valor `moderator` existe na tabela `user`, mas nenhum endpoint concede algo a ele.
- Aplicativo móvel nativo (o site é responsivo e usa a câmera do celular pelo navegador).
- Analytics e cookies não essenciais.

## 6. Métricas de sucesso sugeridas

Nenhuma destas métricas é coletada hoje; servem como ponto de partida.

| Objetivo | Métrica | Como obter |
| --- | --- | --- |
| Ativação | % de cadastros que registram ao menos 3 obras na primeira semana | Consulta em `user` e `user_media_interaction` |
| Engajamento | Membros ativos por semana (publicaram, avaliaram, comentaram ou enviaram mensagem) | Contagem por `created_at` nas tabelas sociais |
| Social | % de membros que seguem alguém; mensagens por conversa | `user_follow`, `private_message` |
| Qualidade da busca | % de buscas em que a pessoa abre um dos 3 primeiros resultados | Exige instrumentação nova |
| Desempenho | Home ≤ 1,5 s (vazia) e ≤ 0,8 s (aquecida); telas de membro ≤ 1,5 s | Metas aprovadas em 17/12/2026 |
| Confiabilidade | Zero respostas 429 visíveis ao usuário por dia | Logs do Render e do Xano |
| Moderação | Tempo até analisar uma denúncia | `report.created_at` × `report.reviewed_at` |

## 7. Pendências pós-lançamento

Detalhes em [PLANO.md](PLANO.md). Em resumo:

- **`verificacoes-pos-lancamento`** (0/9): mensagens com muitas páginas e acessibilidade; denúncia de mensagem chegando ao admin; câmera e galeria em celular real; seletores de imagem em 390 px; fechar o diálogo de bloqueio ao trocar de página; foto de perfil gravada como link de página que não carrega; decisão sobre o plano do Xano e ajuste fino do limitador.
- **`otimizar-performance-pos-lancamento`** (0/8): Home ainda entre 2,3 e 4,7 s em produção; picos isolados; telas de admin não medidas; paginação de biblioteca, listas e feed.
- **`corrigir-testes-colaborador-deploy`**: falta conferir no site publicado as variáveis do Cloudinary no Render, foto, banner, imagem no feed e listas.

## Divergências entre código e specs (18/12/2026)

- `openspec/specs/private-messaging/spec.md` ainda exige que os dois membros se sigam mutuamente. O código (`xano/function/messages/eligibility.xs`) já permite qualquer membro ativo desde o PR #68. O delta está em `openspec/changes/corrigir-testes-colaborador-deploy/specs/` (junto com os de `user-profile`, foto e banner preparados ao escolher, e `media-discovery`, relevância com popularidade) e só entra nas specs principais quando essa change for arquivada com sync.
- `verificacoes-pos-lancamento` 3.2 pede validar links de foto de perfil no editor, mas o editor já não tem campo de link e o Xano só aceita URL nova do Cloudinary do próprio usuário. O problema restante são fotos antigas gravadas antes dessa regra.
- O papel `moderator` existe na tabela `user`, mas nenhum endpoint dá permissões a ele.

---
Fontes: `Codeboxd_main/Codeboxd_main.py` (rotas), `Codeboxd_main/state/social.py`, `state/messages.py`, `state/session.py`, `state/admin.py`, `services/catalog.py`, `services/cloudinary_uploads.py`, `services/translation.py`, `pages/social.py`, `pages/legal.py`; `xano/table/*.xs`; `xano/api/**`; `xano/function/messages/eligibility.xs`; `openspec/specs/` (private-messaging, social-feed, user-lists, user-profile, content-moderation, media-discovery); changes arquivadas de 17 e 18/12/2026; `openspec/changes/verificacoes-pos-lancamento`, `otimizar-performance-pos-lancamento`, `corrigir-testes-colaborador-deploy`.
