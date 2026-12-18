# Linha de base e metas aprovadas (17/12/2026)

Fecha as tarefas 1.3 (linha de base) e 1.5 (metas). As metas abaixo foram aprovadas pelo usuário em 17/12/2026 ("eu aprovo"), depois da proposta de medir e propor metas.

## Ambiente

- App em modo produção local (`reflex run --env prod --single-port`, porta 3030), Xano real (workspace 147717) e provedores reais. Máquina Windows com 7,7 GB de RAM, sob pressão de memória (o primeiro ciclo foi interrompido pelo sistema e retomado só para os roteiros que faltavam).
- Chrome do sistema via Playwright 1.64, headless. Contas: visitante, membro real e administradora, sem registrar nomes, tokens ou conteúdo.
- Viewports 1440×900 (desktop) e 390×844 (celular).
- "Vazio": cache do navegador limpo via CDP antes do carregamento. "Aquecido": segundo carregamento na mesma página.
- "Pronto": o seletor de conteúdo da tela existe e o texto "Carregando" não aparece mais. Limite de 45 s.
- 5 amostras por cenário, 10 s entre amostras. Script: [baseline-2026-12-17-script.py](baseline-2026-12-17-script.py). Dados: [baseline-2026-12-17.json](baseline-2026-12-17.json).
- Limitações: as chamadas Python do servidor ao Xano não são visíveis ao navegador; "app" conta os arquivos do próprio site (JS, CSS, imagens locais). Medição de uma máquina só, sem rede limitada.

## Linha de base (mediana / pior amostra, em ms)

| Jornada | Desktop vazio | Desktop aquecido | Celular vazio | Celular aquecido |
| --- | --- | --- | --- | --- |
| Home visitante | 1182 / 1425 | 819 / 904 | 802 / 944 | 455 / 615 |
| Home membro | 1592 / 2491 | 1024 / 1272 | 1347 / 2012 | 640 / 1168 |
| Ficha de obra | 1943 / 2151 | 556 / 1618 | 2156 / 2477 (1 falha em 5) | 418 / 450 |
| Feed | 339 / 366 | 244 / 276 | 244 / 372 | 216 / 283 |
| Biblioteca | 250 / 313 | 214 / 293 | 288 / 345 | 359 / 382 |
| Listas | 374 / 540 | 239 / 532 | 355 / 584 | 306 / 2878 |
| Perfil (`/conta`) | 470 / 2657 | 308 / 463 | 433 / 546 | 248 / 433 |
| Comunidade | 342 / 977 | 259 / 302 | 352 / 938 | 396 / 5477 |
| Admin: painel | 1682 / 2339 | 1273 / 2090 | 2057 / 6287 | 1224 / 2798 |
| Admin: usuários | 1730 / 4147 | 286 / 387 | 1678 / 1972 | 292 / 358 |
| Admin: filmes | 291 / 382 | 212 / 1716 | 318 / 621 | 226 / 309 |

Contagens (medianas): 30–40 arquivos do app por tela; Home 17–25 imagens TMDB; ficha 32–52 recursos externos (capas, trailers, provedores); admin filmes 32 capas; demais telas 1–9 externos. WebSocket: Home 187–200 KB recebidos; biblioteca aquecida 121 KB; listas 53–87 KB; demais telas ≤ 44 KB. **Nenhum HTTP 429 ou 5xx em 440 carregamentos.**

## Metas aprovadas

Regra geral, para toda jornada: mediana não pode piorar mais de 20% sobre a linha de base, sem aumento de chamadas externas por tela e zero 429/5xx no uso habitual.

Metas de melhoria (medianas, desktop e celular):

| Jornada | Meta vazio | Meta aquecido | Motivo |
| --- | --- | --- | --- |
| Home visitante e membro | ≤ 1,5 s | ≤ 0,8 s | Membro vazio está em 1,6 s e aquecido em 1,0 s; payload WebSocket de ~200 KB é o principal alvo |
| Ficha de obra | ≤ 1,5 s | ≤ 0,6 s | Mais lenta das telas de membro com cache vazio; houve 1 amostra sem ficar pronta em 45 s |
| Feed, biblioteca, listas, perfil, comunidade | ≤ 0,6 s | ≤ 0,5 s | Já atendem; pior amostra ≤ 1,5 s (hoje há picos de 2,6–5,5 s) |
| Admin: painel | ≤ 1,5 s | ≤ 0,8 s | Mais lenta de todas; aquecido não melhora (1,2–1,3 s), sinal de consulta pesada no servidor |
| Admin: usuários | ≤ 1,0 s | ≤ 0,5 s | Vazio 1,7 s contra 0,3 s aquecido |
| Admin: filmes | ≤ 0,6 s | ≤ 0,5 s | Já atende |

Critério de comparação: mesmo script, mesmas contas, mesmos viewports, 5 amostras, mesma máquina; registrar mediana, pior amostra, contagens e 429/5xx. As metas históricas da camada Python/Home (23/10/2026) continuam valendo na camada Python e não são substituídas.

## Prioridades

1. Picos de pior amostra (comunidade 5,5 s, listas 2,9 s, painel admin 6,3 s): investigar antes de otimizar medianas.
2. Painel admin e usuários admin com cache vazio.
3. Ficha de obra com cache vazio e a amostra que não ficou pronta.
4. Payload WebSocket da Home.
