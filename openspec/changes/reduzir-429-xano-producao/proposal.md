## Why

Em 18/12/2026, com o backend publicado no Render (`codeboxd-backend.onrender.com`) e o frontend no Netlify, o usuário relatou que o Xano "trava as requisições". O histórico de requisições do Xano mostrou que o plano atual responde 429 com `Retry-After: 20` quando recebe cerca de 10 pedidos em 20 segundos. Todos os acessos agora saem do mesmo servidor, e um login seguido do feed fez 15 pedidos em 8 segundos; 10 das 57 requisições das últimas 3 horas foram 429. `/auth/me`, `/blocks`, `/profiles` e `/media` se repetem a cada página.

## What Changes

- Limitador de ritmo no transporte do backend: no máximo N pedidos ao Xano por janela de 20 s (padrão 10, ajustável por `XANO_RATE_LIMIT_PER_20S`, `0` desliga). Acima disso o pedido espera a vaga por até alguns segundos em vez de provocar um bloqueio de 20 s; se a espera passar do limite, falha localmente com a mensagem de "Muitas solicitações", sem chamar o Xano.
- `/blocks` passa a usar o cache de navegação já existente (invalidado em qualquer gravação).
- Leituras de referência (`/media` sem busca e `/profiles`) ficam 60 s no cache de navegação, em vez de 15 s.
- Se uma leitura em cache receber 429, a tela usa a última cópia da mesma sessão (até 5 min) em vez de mostrar erro.
- A identidade de navegação de membros é reaproveitada por 60 s em vez de 15 s. Gravações e áreas de admin continuam validando a sessão na hora.

## Capabilities

### New Capabilities

### Modified Capabilities
- `operational-reliability`: proteção contra o limite de requisições do provedor de dados.

## Impact

- Código: `Codeboxd_main/services/api.py`, `Codeboxd_main/state/social.py`, `Codeboxd_main/state/session.py` e testes.
- Configuração: variável opcional `XANO_RATE_LIMIT_PER_20S` (documentada em `.env.example` e `render.yaml`).
- Sem mudanças no Xano. Se o plano do Xano for trocado por um sem limite, basta definir `XANO_RATE_LIMIT_PER_20S=0`.
