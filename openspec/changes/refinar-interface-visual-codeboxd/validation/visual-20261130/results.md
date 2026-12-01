# Evidências de validação visual — 30/11/2026

## Ambiente

Validações executadas no worktree da branch de design, com Python de .venv, Microsoft Edge headless e fixtures sintéticos em memória. As chamadas da aplicação ficaram em localhost; não houve escrita em Xano real, upload Cloudinary ou uso de Docker.

## Compilação e telas

- Compilação: .venv/Scripts/python.exe -m reflex compile --dry — sucesso.
- Capturas em visual-20261130: login, Home, cadastro, redefinição de senha, login/admin demo, comunidade e listas em 1440×900 e 390×844. As telas carregaram a camada visual, sem erros JavaScript ou overflow horizontal.
- A demo administrativa passou de 400 px de largura documental para 390 px em viewport de 390 px.
- Comunidade e listas permaneceram vazias/carregando porque o Xano foi apontado a uma porta local fechada nessa rodada visual; as interações foram cobertas pelo fixture social abaixo.

## Imagens e trilhos

- profile-fallback-20261130: avatar, banner e capa com URL vazia; capturas desktop/celular e editor do perfil abre/fecha.
- profile-broken-final-20261130: URLs sintéticas quebradas para avatar, banner e capa; os três fallbacks renderizaram, sem erros de página ou overflow. O fallback do banner ocupa a área inteira e centraliza o ícone.
- profile-present-mixed-20261130: avatar e capa sintéticos válidos carregaram com naturalWidth 80; banner quebrado exibiu fallback. As requisições de imagem foram interceptadas localmente, sem acesso externo.
- visual-20261130/catalog-rail-drag.json: todos os cenários existentes do trilho passaram; sem requisições ou WebSockets inesperados.

## Comportamento com fixtures

- social-acceptance-elevated-20261130/result.json: 8/8 cenários passaram em 1440 px e 390 px, sem erros JavaScript nem overflow. Inclui edição de publicação, remoção de obra associada, inclusão de obra em lista e adição pela página de detalhes.
- admin-acceptance-20261130/result.json: gerenciamento de usuários e reports passaram nos dois tamanhos.
- admin-catalog-actions-verified3-20261130: edição, cancelamento/confirmação de exclusão e cadastro manual sem capa passaram nos dois tamanhos. Os registros existiram apenas na fixture em memória.
- O roteiro amplo de catálogo parou na troca para Livros com a busca de provedor externo indisponível no ambiente local. Ações de catálogo foram então validadas no tipo Filme, que não depende dessa busca. A rotina de estado/provedor não foi alterada.

## Validação OpenSpec

openspec validate refinar-interface-visual-codeboxd --type change passou. A change está válida; skip_specs aceitou zero deltas.

## Limites

As capturas headless e fixtures não substituem o aceite manual do usuário; essa tarefa permanece aberta em tasks.md. Não houve commit, push, merge ou deploy.