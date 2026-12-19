## Why

Em 18/12/2026 a change `otimizar-performance-app` foi fechada pela decisão "Medir e fechar": a medição no site publicado (Netlify + Render gratuito) mostrou feed, biblioteca, listas, perfil e comunidade dentro das metas de 17/12 e nenhum 429, mas a Home ficou entre 2,3 e 4,7 s (meta 1,5 / 0,8 s), houve picos isolados, e as telas de admin não puderam ser medidas. Esta change recebe esse resto, para depois do lançamento.

## What Changes

- Reduzir o tempo da Home em produção (payload do WebSocket de ~200 KB, provedores de capas, trilhos).
- Investigar e reduzir os picos de pior amostra (Home no celular, ficha aquecida no desktop, listas).
- Medir e otimizar as telas de admin com uma conta de admin de teste.
- Validar cadastro e recuperação sob lentidão e 429.
- Avaliar otimizações de consulta e paginação da biblioteca e das listas, e de posts, curtidas e comentários, que nunca chegaram a ser aprovadas.
- Repetir a jornada completa no site publicado e comparar com as metas aprovadas.

## Capabilities

### New Capabilities

### Modified Capabilities

## Impact

- Código do app (estado e páginas da Home, admin, biblioteca, listas e feed), sem mudança de contrato no Xano sem aprovação.
- Medição sempre no site publicado, respeitando o limite do Xano (pausa entre amostras).
