# Backup e comparação do workspace Xano (17/12/2026)

Somente leitura. Nenhum contrato, tabela, variável ou registro foi alterado.

## Backup

- Exportação `GET /api:meta/workspace/147717/multidoc` com `env=false` e `records=false` (sem variáveis de ambiente nem dados), feita com o token do perfil `default` do CLI Xano, sem imprimi-lo.
- Arquivo salvo fora do repositório: `Codeboxd-backups/xano-cloudinary-20261217/workspace-147717-multidoc.xs` (179.844 bytes, 98 blocos, SHA-256 iniciado por `2b7dff87ccbf6b50`). A mesma pasta guarda `comparacao.json`.

## Método

Cada arquivo `xano/**/*.xs` do repositório (base: branch `docs/aceites-navegador-20261217`, igual a `origin/main` em `xano/`) foi casado com o bloco remoto pelo cabeçalho (`query <rota> verb=<método>`, `table`, `function`, `addon`). A comparação ignora linhas `guid`, espaços, aspas e vírgulas, porque a exportação reformata objetos (`{a: 1, b: 2}` vira um campo por linha) e remove aspas de nomes simples. Diferenças restantes são de conteúdo.

## Resultado

107 arquivos locais: **59 iguais**, **39 divergentes**, **9 ausentes** no Xano. Nenhum bloco existe só no Xano.

Ausentes no Xano: `addon/search_list_creator`, `addon/search_list_custom_count`, `addon/search_list_default_count`, `GET admin/me`, `GET admin/post-image-reconciliation-candidates`, `POST admin/reports/{id}/remove-target`, `GET likes`, `GET lists/{id}`, `GET lists/public/{id}`.

Divergências relevantes para a cadeia Cloudinary de publicações:

| Arquivo | Natureza observada |
| --- | --- |
| `table/post_image_asset.xs` | Repositório acrescenta estado `cleanup_claimed` e campos com padrão |
| `table/post.xs` | Ajuste de campo opcional/padrão |
| `api/codeboxd/post_image_uploads_POST.xs`, `post_image_uploads_id_GET.xs` | Repositório devolve mais campos (`attempt_count`, `created_at`, `updated_at`, `retain_until`) e padrões explícitos |
| `api/codeboxd/admin_post_image_cleanup_*` (3) | Versões de claim/result/candidatos diferentes das publicadas |
| `api/codeboxd/admin_post_image_reconciliation_candidates_GET.xs` | Ausente no Xano |
| `function/PostImages/create_post.xs`, `update_post.xs`, `queue_cleanup.xs` | Padrões booleanos e campos novos |
| `api/codeboxd/posts_POST.xs`, `posts_id_PUT.xs`, `posts_GET.xs` | `posts_GET` muito diferente (filtros/paginação); os demais com campos e padrões novos |

Outras divergências fora da cadeia, a reconciliar pelas changes que as originaram: moderação (`moderation_hidden` em `media_GET`, `media_id_GET`, `lists_id_items_POST`, `set_media_list_status`, `admin_dashboard_GET`), busca de listas e perfis (`lists_public_GET`, `profiles_GET`), denúncias (`reports_POST`, `table/report.xs`, `admin_reports_GET`), administração (`admin_catalog_GET`, `admin_users_GET`), recuperação de senha (`request_reset_link_GET`, `generate_magic_link`), sessão (`require_current_session`), `table/profile.xs` (`banner_url`, já no repositório e não publicada), `table/user.xs`, `table/media.xs` e `workspace/pedros_workspace.xs` (um valor `true` remoto contra `false` local).

## Consequência para a publicação

O repositório está à frente do Xano em várias changes já arquivadas. Publicar a cadeia Cloudinary isoladamente exige publicar junto suas dependências de tabela (`post_image_asset`, `post`) e funções (`PostImages/*`). Divergências fora da cadeia não entram na tarefa 3.3 desta change: cada uma precisa da sua própria prévia e leitura de volta, porque algumas podem refletir ajustes feitos direto no Xano. A tarefa 3.3 continua aberta e cada publicação será precedida de prévia por arquivo.
