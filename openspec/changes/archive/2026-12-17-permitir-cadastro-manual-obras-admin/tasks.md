## 1. Interface e estado administrativo

- [x] 1.1 Trocar entrada de fonte livre por seletor com opção Manual; esconder ID apenas para cadastro manual e manter ID obrigatório para provedor. Componente Reflex compilado; verificação visual em navegador ainda pendente.
- [x] 1.2 Aceitar título sem ID apenas no modo manual e manter validações de tipo/fonte/ID para provedores; cobrir os caminhos com testes.
- [x] 1.3 Confirmar localmente a apresentação de obra sem identidade externa pelo ID interno e o retorno vazio do enriquecimento de provedores.

## 2. Contratos Xano

- [x] 2.1 Tornar `media.external_source` e `media.external_id` opcionais sem modificar registros nem índice único de `identity_key`; publicado e confirmado por leitura.
- [x] 2.2 Atualizar `POST /admin/catalog` para aceitar manual, validar sessão e admin, gerar UUID interno e persistir os campos externos como nulos; preservar deduplicação dos provedores. Publicado e confirmado por leitura.
- [x] 2.3 Confirmar em Xano que `/media/{id}` retorna uma obra manual pelo ID interno após uma criação real.

## 3. Pré-voo, publicação e validação

02/12/2026 — regressão local na `.venv`: `python -m unittest discover -s tests -p test_admin_manual_catalog_contract.py` passou 8/8 e `python -m unittest discover -s tests -p test_admin.py` passou 40/40. O segundo comando registrou falhas de conexão com provedores de catálogo durante a execução; as asserções passaram. Sem criação real no Xano ou sessão administrativa de navegador. Os itens 2.3 e 3.4 seguem abertos.

- [x] 3.1 Rodar testes administrativos/catálogo, testes de detalhe de mídia, Reflex compile e `git diff --check`; registrar evidências.
- [x] 3.2 Confirmar workspace/branch, salvar backup privado e aprovar dry-run com exatamente duas operações, zero warnings e nenhum dado/ambiente.
- [x] 3.3 Publicar os dois contratos, ler de volta e confirmar que nenhum contrato fora do escopo mudou.
- [x] 3.4 Na sessão administrativa do navegador, criar uma obra manual, confirmar que ela aparece na listagem e abrir seu detalhe pelo ID interno; não excluir sem autorização explícita de descarte.
- [x] 3.5 Validar a change e revisar que README e trabalhos preexistentes permaneceram intactos.

28/11/2026: 56 testes locais pertinentes passaram, incluindo criação/listagem simuladas e abertura do detalhe com `GET /media/{id}` simulado; compilação Reflex passou. Isso não confirma persistência real no Xano nem o fluxo de navegador. A leitura pós-publicação dos dois contratos está registrada em `validation-2026-11-27.md`; não foi feita nova publicação ou mutação remota nesta sessão. Consulte `validation-2026-11-28.md` para a separação de evidências.

## Aceite em navegador e Xano real — 17/12/2026

- App local em produção (`reflex run --env prod --single-port`, porta 3030) sobre `origin/main` `04c5595`, com sessão administrativa real num Chrome controlado por Playwright. O login foi feito pelo usuário.
- Em `/admin/catalog/movies`, "Adicionar obra" com a fonte "Cadastro manual": o campo de ID externo some, como esperado. A obra "Aceite manual 17-12-2026" (2026, sem capa) foi cadastrada com o aviso "Obra cadastrada no catálogo." e aparece na listagem ao pesquisar o título.
- Xano real: a tabela `media` (lida pela Metadata API) tem a linha `id 279`, `media_type movie`, `external_source` vazio. `GET /media/279` devolveu a obra pelo ID interno (tarefa 2.3).
- `/obra/279` abriu o detalhe com título e placeholder de capa, para admin e usuário comum, em 1440px e 390px, sem rolagem horizontal (tarefa 3.4). O primeiro acesso, com cache frio, levou mais de 6 s; os seguintes, 1,2 s.
- A obra 279 foi mantida, sem exclusão, conforme esta tarefa. Ela também recebeu uma capa de teste no aceite de `hospedar-avatar-e-capas-manuais-cloudinary`.
- Limite: a busca pública `GET /media?search=` não encontra a obra. Isso pertence a `incluir-obras-manuais-na-busca` (3.2).
