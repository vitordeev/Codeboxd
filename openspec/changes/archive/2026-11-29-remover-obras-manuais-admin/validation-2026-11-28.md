# Validacao da remocao de obras manuais

Data: 28/11/2026. Contrato somente local; nenhum dado real foi criado, alterado ou excluido.

## Referencias verificadas

`media` e referenciada por `user_media_interaction` (avaliacoes/reviews e status), `user_media_list_status`, `user_list_item` e `post`. Reports direcionados a obra usam `report.target_type == "media"` e `target_id` textual. O endpoint proposto bloqueia quando qualquer dessas referencias existe; nao ha exclusao em cascata.

## Alteracao e validacao local

- Adicionado contrato local `DELETE /admin/catalog/{id}` no grupo `Codeboxd`, com sessao/admin, origem manual, lock e contagem de referencias.
- O painel apresenta acao apenas para obras salvas sem identidade externa, pede confirmacao e informa sucesso/erro; cancelar nao envia requisicao.
- `python -m unittest tests.test_admin tests.test_admin_manual_catalog_contract`: 40 testes aprovados.
- `.venv\\Scripts\\python.exe -m reflex compile --dry`: compilacao aprovada.
- `openspec validate remover-obras-manuais-admin --type change`: aprovado.
- `git diff --check`: sem erros; avisos LF/CRLF em arquivos locais.

## Xano e navegador

- Nao havia endpoint DELETE administrativo nos contratos locais antes desta mudanca. O endpoint novo nao foi submetido a validacao de sintaxe remota nem publicado.
- Alvo proposto para revisao futura: workspace Xano usado pelos endpoints Codeboxd, grupo `Codeboxd`, metodo/rota `DELETE /admin/catalog/{id}`. Confirmar a branch/workspace selecionados antes de publicar.
- O ultimo alvo autenticado documentado para a change de catalogo manual e workspace `147717`, branch `v1` (registrado como live em 27/11/2026); nao foi revalidado nesta rodada. Planejamento de publicacao: revisar e validar este unico arquivo no workspace `147717`/branch `v1`, grupo `Codeboxd`, rota `DELETE /admin/catalog/{id}`; sem modificar tabelas, variaveis, outros endpoints ou registros. Confirmar o alvo novamente antes de qualquer escrita.
- Nenhum registro descartavel foi criado, conforme a exigencia de avisar antes. Nenhum dado real foi apagado.
- Validacao visual no navegador e exclusao integrada pendentes. O botao nao funcionara contra o Xano ate que o endpoint seja publicado.
