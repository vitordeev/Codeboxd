## Context

Medição de 18/12/2026 (histórico do Xano, últimas 3 h): 57 requisições, 10 com 429, pico de 19 em 20 s, todas com `Retry-After: 20`. O 429 chega no 11º pedido dentro da janela. O Render roda um único processo Reflex (sem Redis o Reflex usa 1 worker), então um limitador em memória do processo enxerga todo o tráfego do backend para o Xano.

Já existem: cache de navegação por sessão de 15 s em `SocialState._call` (invalidado a cada gravação, com deduplicação de leituras simultâneas), reaproveitamento de identidade por 15 s para membros e tentativa automática de 429 só quando o `Retry-After` é ≤ 3 s.

## Goals / Non-Goals

**Goals:** não provocar 429 no uso habitual de uma ou poucas pessoas; quando o limite for atingido, mostrar dados recentes em vez de erro; nenhuma mudança de permissão ou de dados privados.

**Non-Goals:** cache compartilhado entre contas (cada chave de cache continua incluindo o token); mudanças no Xano; trocar o plano do Xano.

## Decisions

- **Janela deslizante de 20 s no transporte (`api.request`).** Antes de cada pedido, reserva uma vaga; se a janela estiver cheia, espera até liberar, por no máximo 15 s (dentro do prazo de 20 s já existente; era 8 s na primeira versão, ampliado depois da validação em produção). Sem vaga em 15 s, levanta `APIError(429)` local com o tempo restante. Padrão 10 por 20 s, ajustável por `XANO_RATE_LIMIT_PER_20S`; `0` desliga. Alternativa descartada: só cachear, porque não impede rajadas de páginas novas.
- **Sem bloqueio global após 429.** Avaliado e descartado na implementação: com o limitador o 429 fica raro, e o bloqueio global quebrava cenários em que só uma rota é limitada. A tentativa curta existente (`Retry-After` ≤ 3 s) continua.
- **`/blocks` no cache de navegação.** A lista de bloqueios só muda por gravação desta mesma sessão (bloquear/desbloquear), e toda gravação já limpa o cache.
- **TTL de 60 s para `/media` sem busca e `/profiles`.** São referências do catálogo e da comunidade; um atraso de até 1 min para ver obra ou membro novo de outra conta é aceitável. As demais leituras continuam com 15 s.
- **Cópia anterior em 429.** O cache guarda a última resposta por até 5 min; a cópia vencida só é usada quando a leitura nova responde 429. Continua por sessão (a chave tem o token) e é apagada em gravação, troca de conta e logout como hoje.
- **Identidade de navegação de membros por 60 s.** Só a interface reaproveita; gravações usam validação nova e o Xano recusa token inválido. Admin segue validando a cada guarda.

## Risks / Trade-offs

- [Espera de até 15 s numa página em rajada] → melhor que um bloqueio de 20 s; o cache reduz quantas páginas chegam a esperar.
- [Mais de um processo no futuro] → o limitador passa a ser por processo; registrado no `.env.example`.
- [Dado de outra conta aparece até 60 s depois] → aceitável para catálogo e lista de membros; feed, posts e mensagens não mudam de TTL.
