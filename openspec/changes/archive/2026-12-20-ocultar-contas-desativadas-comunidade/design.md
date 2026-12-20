## Decisões

- **Filtrar depois da consulta, na própria rota.** A rota busca os ids de usuários desativados (`db.query user`, só o `id`) e remove esses perfis com um `api.lambda`, o mesmo padrão da lista de bloqueios. A tabela `profile` não muda e não há migração. Com poucos usuários, a consulta extra é barata.
- **A paginação pode devolver menos itens que `per_page`.** Na busca, `total` desconta os perfis ocultos da página atual. Isso é aceitável no volume atual; se a base crescer, o caminho é guardar o status na tabela `profile`.
- **Perfil individual com 404**, a mesma resposta de perfil inexistente, para não revelar que a conta existe.
- Publicação com o mesmo fluxo do dia: backup do remoto, prévia (só as 2 rotas mudam), aplicação, conferência e teste no site publicado.
