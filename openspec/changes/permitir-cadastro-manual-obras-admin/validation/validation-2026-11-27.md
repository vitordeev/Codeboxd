# Validação — cadastro manual no catálogo administrativo

Data: 2026-11-27. Branch do app: `develop`.

## Implementação local

- O formulário administrativo agora oferece `Cadastro manual`; nesse modo não renderiza o campo de ID externo. O envio manual requer título e tipo, omitindo `external_id` do payload. Provedores mantêm a validação existente.
- O XanoScript local aceita ID externo opcional, valida o modo manual e cria `identity_key` com UUID. Os campos `external_source` e `external_id` persistem nulos.
- Registros sem provedor continuam com ID interno. O enriquecimento externo retorna vazio para obra manual.
- Testes: `python -m unittest tests.test_admin_manual_catalog_contract tests.test_admin tests.test_media_progressive tests.test_catalog_import_and_report_removal` — **52 aprovados**.
- Reflex: `python -m reflex compile --dry` — **aprovado**.
- `git diff --check` — **aprovado**; avisos somente sobre conversão LF/CRLF no Windows.

## Xano

- Leitura autenticada confirmou workspace `147717`, branch `v1` marcada como live, e os contratos antigos exigindo ID externo.
- O primeiro dry-run revelou uma terceira operação: adição de `moderation_hidden`, ausente na tabela remota e presente no arquivo local. Essa operação foi retirada do candidato; o delta final foi montado sobre o contrato remoto, alterando apenas a nulabilidade de `external_source` e `external_id`.
- Dry-run final: exatamente duas operações (`media` update e `admin/catalog POST` update), zero avisos, sem records/env e sem deletes.
- A primeira publicação recebeu 400 por lock da tabela `media` (ref. `85bd7415-0ed3-463b-8595-7368f9e2040f`). A leitura posterior confirmou que nenhum contrato havia sido aplicado. Uma tentativa manual posterior foi concluída.
- Leitura pós-publicação confirmou os campos externos opcionais, o endpoint aceitando `manual`, 2 contratos alterados, 0 contratos não relacionados alterados, 0 criados e 0 removidos.
- Backup de contratos e respostas detalhadas ficam em `.local/manual-catalog-deployment-2026-11-27-attempt3/`, ignorado pelo Git. Não contém registros ou variáveis de ambiente.

## Pendências de aceite

- A inclusão real pelo navegador ainda precisa ser feita com a sessão administradora; não foi criado registro de teste nem obra real nesta rodada.
- A verificação visual da mudança no navegador e o teste de listagem/detalhe continuam abertos. A compilação confirma que o app Reflex aceita a interface.
- A diferença preexistente `moderation_hidden` entre a tabela local e a remota ficou fora desta publicação e deve ser tratada em change própria.
