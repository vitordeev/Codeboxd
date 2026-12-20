<p align="center">
  <img src="assets/codeboxd-logo.svg" width="88" alt="Logo do Codeboxd">
</p>

<h1 align="center">Codeboxd</h1>

<p align="center">
  Rede social para registrar e compartilhar filmes, séries, animes e livros.<br>
  <strong>Projeto acadêmico</strong> · versão beta publicada
</p>

<p align="center">
  <a href="https://codeboxds.netlify.app"><strong>Abrir o app</strong></a>
</p>

<p align="center">
  <img src="assets/robos/robo-busca.svg" width="180" alt="">
  <img src="assets/robos/robo-feed.svg" width="180" alt="">
  <img src="assets/robos/robo-mensagens.svg" width="180" alt="">
</p>

## Sobre o projeto

O Codeboxd é um projeto acadêmico desenvolvido por uma equipe de três estudantes. A ideia é um lugar para buscar uma obra, avaliar, montar listas e conversar com outras pessoas sobre o que se assiste e lê.

O objetivo foi ir além do protótipo e levar o app até a produção, com deploy real, segurança, testes automatizados e documentação de cada decisão.

## Funcionalidades

- **Busca e descoberta:** pesquisa de filmes, séries, animes e livros com ranking de relevância, e navegação por categoria.
- **Ficha da obra:** sinopse, gêneros, elenco, onde assistir, trailers e recomendações quando a fonte oferece.
- **Avaliações, biblioteca e listas:** nota, crítica com aviso de spoiler, status ("Quero ver / ler", "Já assisti / li") e listas públicas ou privadas.
- **Feed:** publicações com imagem, curtidas e comentários.
- **Comunidade e perfis:** seguir pessoas, perfil com foto e capa.
- **Mensagens privadas:** conversas entre membros, com fotos tiradas pela câmera ou escolhidas na galeria, bloqueio e denúncia.
- **Administração:** painel com métricas, gestão de contas, catálogo manual com capas e fila de denúncias com remoção do conteúdo.

## Arquitetura

```mermaid
flowchart LR
    U[Navegador] -->|HTML estático| N[Netlify<br>frontend Reflex]
    U <-->|WebSocket| R[Render<br>backend Reflex em Python]
    R -->|REST| X[(Xano<br>API e banco de dados)]
    R -->|upload assinado| C[Cloudinary<br>imagens]
    X -->|verifica o arquivo| C
    R -->|catálogo| T[TMDB e outras fontes]
```

- **Reflex** (Python) gera a interface em React. O frontend é exportado como site estático na Netlify; o estado e os eventos rodam no backend Python no Render.
- **Xano** guarda os dados e as regras de negócio. Os endpoints em XanoScript ficam versionados na pasta [`xano/`](xano/) e são publicados por script, com backup, simulação e conferência depois de publicar.
- **Cloudinary** recebe as imagens por upload assinado. O Xano confere o arquivo antes de aceitar, e imagens que deixam de ser usadas entram numa fila de limpeza supervisionada.

## Tecnologias

| Camada | Tecnologia |
| --- | --- |
| Frontend e backend | Python, [Reflex](https://reflex.dev) 0.9 |
| API e banco de dados | [Xano](https://www.xano.com) (XanoScript) |
| Imagens | [Cloudinary](https://cloudinary.com) |
| Catálogo | [TMDB](https://www.themoviedb.org) e outras fontes públicas |
| Hospedagem | Netlify (frontend) e Render (backend) |
| Testes | unittest e Playwright |
| Planejamento | [OpenSpec](openspec/): proposta, design, tarefas e evidência para cada mudança |

## Segurança e privacidade

- Sessões revogáveis: todo endpoint autenticado confere se a sessão ainda é válida.
- Papéis de membro e administrador conferidos no servidor, com testes na API publicada.
- Limites contra spam em publicações, comentários, denúncias, conversas, cadastro e uploads.
- Cookies `Secure` e `SameSite`, limite de tamanho e de quantidade nos arquivos enviados.
- Auditoria de segurança com checklist antes do lançamento.
- [Termos de Uso](https://codeboxds.netlify.app/termos) e [Política de Privacidade](https://codeboxds.netlify.app/privacidade) de acordo com a LGPD.

## Qualidade

- Mais de mil testes automatizados cobrem estado, contratos da API, regras de segurança e páginas.
- Fluxos verificados com Playwright no computador (1440 px) e no celular (390 px).
- Cada mudança do projeto tem uma change no [OpenSpec](openspec/changes/) com tarefas e evidências da validação.

## Executar localmente

Requisitos: Python 3.12 ou mais novo.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env   # preencha com os endereços e chaves das suas integrações
python -m reflex run
```

O arquivo `.env` guarda as chaves das integrações (Xano, TMDB, Cloudinary e e-mail) e nunca deve ser versionado. Sem essas chaves o app abre, mas busca, login e dados remotos não funcionam.

Para rodar os testes:

```powershell
python -m unittest discover -s tests
```

## Estrutura do repositório

| Pasta | Conteúdo |
| --- | --- |
| [`Codeboxd_main/pages`](Codeboxd_main/pages) | Páginas (descoberta, obra, feed, listas, perfil, mensagens, admin) |
| [`Codeboxd_main/state`](Codeboxd_main/state) | Estado e eventos do Reflex |
| [`Codeboxd_main/services`](Codeboxd_main/services) | Clientes da API, catálogo, uploads e mensagens |
| [`xano/`](xano/) | Endpoints, funções e tabelas do Xano em XanoScript |
| [`assets/`](assets/) | Estilos, logo e ilustrações dos robôs |
| [`tests/`](tests/) | Testes automatizados |
| [`tools/`](tools/) | Scripts de build, publicação e manutenção |
| [`openspec/`](openspec/) | Especificações e histórico das mudanças |
| [`docs/produto`](docs/produto) | Requisitos, fluxos do usuário e esquema do banco |

## Limitações conhecidas

- É uma versão beta: a API do Xano tem limite de requisições, e muitos acessos ao mesmo tempo podem gerar erros temporários.
- O backend no Render pode levar alguns segundos para responder no primeiro acesso depois de um período parado.
- Nem toda obra tem capa, trailer ou informação de onde assistir; isso depende das fontes do catálogo.
- Ainda não há exclusão de conta pelo próprio usuário: o pedido é feito pelo e-mail informado na Política de Privacidade.

## Créditos

Dados e imagens de filmes e séries fornecidos pela API do TMDB. Este projeto não é endossado nem certificado pelo TMDB.
