## 1. Home e picos (herdado de otimizar-performance-app 4.4, 5.4 e prioridade 1)

- [ ] 1.1 Diagnosticar a Home em produção (WebSocket, provedores, trilhos), propor otimização e obter aprovação.
- [ ] 1.2 Aplicar e medir; Home ≤ 1,5 s vazio e ≤ 0,8 s aquecido, desktop e celular.
- [ ] 1.3 Investigar os picos de pior amostra (Home celular, ficha aquecida desktop, listas) e reduzir para ≤ 1,5 s nas telas de membro.

## 2. Telas e fluxos não medidos (herdado de 2.3, 2.4, 8.1–8.4)

- [ ] 2.1 Cadastro e recuperação sob lentidão e 429, com feedback e preservação da entrada.
- [ ] 2.2 Medir as telas de admin com conta de admin de teste, propor e aplicar otimizações aprovadas, validar mutações administrativas e comparar com as metas.

## 3. Otimizações nunca aprovadas (herdado de 6.2, 6.4, 7.1–7.4)

- [ ] 3.1 Biblioteca e listas: consulta e paginação, sem N+1, com listas pequenas e grandes.
- [ ] 3.2 Perfis, comunidade e feed: leituras, posts, upload, curtidas e comentários, sem omissões, duplicações ou mudança de permissões.

## 4. Fechamento (herdado de 9.1)

- [ ] 4.1 Jornada completa no site publicado (visitante, membro e admin) contra as metas, com registro por camada.
