## 1. Implementação

- [x] 1.1 Limitador de janela de 20 s em `services/api.py`, com `XANO_RATE_LIMIT_PER_20S` (padrão 10, `0` desliga) em `.env.example` e `render.yaml`; testes de espera, estouro local, janela liberada, desligado e valor inválido. Evidência: `tests/test_xano_rate_limiter.py` (6 OK). O bloqueio global após 429 foi descartado (ver design).
- [x] 1.2 `/blocks` no cache de navegação, TTL de 60 s para `/media` sem busca e `/profiles`, cópia anterior (até 5 min) quando a leitura recebe 429; testes de TTL, invalidação por gravação, troca de conta e uso da cópia só em 429. Evidência: `tests/test_navigation_cache_429.py` (6 OK).
- [x] 1.3 Identidade de navegação de membros por 60 s; testes confirmando admin e gravações com validação nova. Evidência: `tests/test_session_navigation_performance.py` (expiração ajustada para 60 s; teste de gravações e admin inalterado e aprovado).
- [x] 1.4 Suíte completa e `reflex compile` aprovados. Evidência: [validacao-local-2026-12-18.md](validation/validacao-local-2026-12-18.md).

## 2. Validação em produção

- [x] 1.5 Ampliar a espera máxima do limitador de 8 s para 15 s depois da primeira validação em produção (aviso local apareceu quando outra sessão já tinha usado a janela). Teste `test_wait_up_to_fifteen_seconds_still_sends`; suíte completa 1001 OK. [Evidência](validation/producao-2026-12-18.md).

- [x] 2.1 Depois do merge e do deploy no Render, repetir login → feed → mensagens → perfil → listas com conta de teste e comparar pedidos e 429 no histórico do Xano com a medição de 18/12 (15 pedidos em 8 s, 10 de 57 com 429). 18/12 20h06 (primeira versão, espera 8 s): 0 de 27 com 429 no Xano, mas o feed e as mensagens mostraram o aviso local logo após o login. 18/12 20h23 (espera de 15 s): jornada pelo menu com 9 telas, nenhum aviso e 0 de 20 com 429; recarga completa logo após o login ainda gera 2 de 20 com 429 (ajustes em `verificacoes-pos-lancamento` 4.2). [Evidência](validation/producao-2026-12-18.md).
