## Context

Herda de `otimizar-performance-app` (arquivada em 18/12/2026) a linha de base de 17/12, as metas aprovadas, o inventário de rotas e a medição de produção de 18/12 (`validation/producao-2026-12-18.md` da change arquivada). O backend roda no Render gratuito, com um worker, e o Xano limita a 10 pedidos por 20 s.

## Goals / Non-Goals

**Goals:** Home dentro de 1,5 s (vazio) e 0,8 s (aquecido) em produção; pior amostra de cada tela ≤ 1,5 s nas telas de membro; telas de admin medidas e comparadas às metas.

**Non-Goals:** trocar de plano no Render ou no Xano (decisão do usuário, registrada à parte); redesenho visual.

## Decisions

- Medir sempre no site publicado com o script de 18/12 (`producao-2026-12-18-script.py`), 3 a 5 amostras por cenário e pausa de 20 s.
- Cada otimização é aprovada antes e tem antes/depois registrado.
- Primeiro a Home (maior distância da meta), depois os picos, depois o admin.

## Risks / Trade-offs

- [O servidor gratuito oscila] → comparar sempre medianas e piores amostras do mesmo dia e repetir quando houver dúvida.
