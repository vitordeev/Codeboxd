## Por quê

O usuário vai divulgar o projeto no LinkedIn e pediu três coisas:
- melhorar as ilustrações dos robôs, mantendo o mesmo design mas com uma posição diferente para cada página ou funcionalidade;
- melhorar o logo;
- deixar o README apresentável.

Hoje existem só duas ilustrações em PNG (`mascot.png`, `mascot-login.png`, até 840 KB), repetidas na Início, no login, no cadastro e na 404. O README é de 22/11: não descreve a arquitetura nem as funções novas e não diz que é um projeto acadêmico.

## O que muda

- **Família de robôs em SVG,** com 11 cenas que mantêm a anatomia do mascote atual: cabeça-visor, olhos amarelos, orelha de rolo de filme, corpo preto com faixas amarelas, braços e pernas oliva, botas com sola amarela. Cada cena tem uma pose e no máximo dois objetos: busca, boas-vindas, cadastro, feed, mensagens, listas, perfil, curtir, vazio, erro 404 e admin.
- **Uso por página:** Início (busca), login (boas-vindas), cadastro (cadastro), 404 (erro), e os estados vazios de mensagens, feed, listas, biblioteca e da fila de denúncias do admin.
- **Logo:** o mesmo conceito (cubo com `<>` na face esquerda e "play" na direita), redesenhado com faces sólidas e a fita da tampa, legível de 16 px a 220 px. O `favicon.ico` é gerado a partir dele.
- **README:** reescrito para recrutadores. Diz que é um projeto acadêmico e traz demonstração, arquitetura, tecnologias, segurança e LGPD, testes, como rodar, crédito ao TMDB e as limitações.

Fora do escopo: as etapas de redesign R1–R8 (tokens, fontes e cards) e o vídeo de demonstração, que é gravado fora do repositório.

## Capacidades

### Capacidades modificadas

- `character-illustrations`: cenas por página em SVG.
- `brand-logo`: símbolo redesenhado com o mesmo conceito.

## Impacto

`assets/` (novos SVGs, logo e favicon), `pages/login.py`, `pages/account.py`, `pages/social.py`, `pages/messages.py`, `pages/admin.py`, `assets/codeboxd.css`, `README.md` e testes. Os PNGs antigos saem do uso, mas ficam no Git.
