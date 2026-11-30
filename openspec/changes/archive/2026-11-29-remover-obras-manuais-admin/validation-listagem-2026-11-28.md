# Validacao de acoes nos cards do catalogo

Data: 28/11/2026. Validacao local com respostas simuladas; sem Xano ou navegador.

## Causa observada

O catalogo usa um unico renderer (`_admin_catalog_card`) em `rx.foreach(AdminState.catalog_items, ...)`. A condicao anterior escondia o bloco inteiro de acoes quando `id == ""`. O backend `/admin/catalog` retorna IDs internos nas paginas; sugestoes externas complementares sao elementos somente de exibicao e recebem `id == ""`. Por isso estes itens nao representam registros editaveis/excluiveis. A interface agora sempre mostra ambos os controles; registros salvos permitem edicao e somente obras manuais habilitam exclusao. Sugestoes sem ID e obras externas mostram os botoes desabilitados e uma explicacao visivel/acessivel.

## Evidencias

- Teste `test_catalog_keeps_saved_ids_for_initial_search_and_later_pages` confirma IDs internos preservados na listagem inicial, busca e pagina 2, e abertura dos controles com esses registros.
- Teste `test_edit_and_delete_work_from_initial_search_and_later_catalog_pages` executa PUT, DELETE e atualizacao em estado local nos tres caminhos; a obra excluida some da lista sem reload.
- `python -m unittest tests.test_admin tests.test_admin_manual_catalog_contract`: 43 testes aprovados.
- `.venv\\Scripts\\python.exe -m reflex compile --dry`: compilacao aprovada.
- `openspec validate remover-obras-manuais-admin --type change` e `git diff --check`: aprovados; diff check reportou apenas avisos existentes de LF/CRLF.

## Limites

- Os testes simulam respostas do Xano. A exclusao real continua dependente da publicacao do endpoint DELETE documentada em `validation-2026-11-28.md`.
- O navegador nao foi validado nesta sessao.
- Nenhuma obra de teste foi criada/excluida. Antes de qualquer teste remoto, a administradora sera avisada e sera usada apenas uma obra descartavel.
