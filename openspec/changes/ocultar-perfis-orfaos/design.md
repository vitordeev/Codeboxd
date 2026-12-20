## Decisões

- **Lista de ids visíveis em vez de lista de desativados.** A rota consulta `user` (só `id` e `account_status`) e monta o conjunto de ids com conta não desativada; um perfil só aparece se o seu `user_id` estiver nesse conjunto. Assim, órfãos e desativados ficam de fora pela mesma regra.
- Os perfis órfãos continuam no banco. Se algum dia o usuário for recriado com o mesmo id, o perfil volta a aparecer, o que é o esperado.
