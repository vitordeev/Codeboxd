# Medição do limite do Xano — 18/12/2026, cerca de 19h20

Fonte: histórico de requisições do Xano (Metadata API, somente leitura), últimas 3 horas, depois da publicação no Render e no Netlify. Sem tokens, IPs, e-mails ou endereço da instância neste registro.

- 57 requisições; 47 com 200 e 10 com 429. Todas as respostas 429 traziam `Retry-After: 20`.
- Pico de 19 requisições em 20 s.
- Login de admin seguido do feed: 15 pedidos em 8 s. O 11º pedido da janela já recebeu 429, e os seguintes também, até a janela passar.
- Rotas mais chamadas: `GET /media` (15), `GET /auth/me` (11), `GET /blocks` (6), `GET /conversations` (5), `GET /profiles/{id}` (5), `GET /profiles` (3).
- Rotas que receberam 429: `/blocks` (3), `/conversations` (2), `/profiles/{id}` (2), `/lists`, `/auth/me`, `/feed`.
- Duração média de cada resposta: 0,13 s. O Xano é rápido; o problema é o número de pedidos por janela, não a velocidade.

Conclusão: limite prático de 10 pedidos por 20 s para todo o tráfego do backend. Base da change `reduzir-429-xano-producao`.
