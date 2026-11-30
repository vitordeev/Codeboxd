# Validação — cadastro manual administrativo

Data: 28/11/2026. Branch: `develop`.

## Evidência local

- O estado administrativo aceita `external_source="manual"`, exige título e omite `external_id` do payload.
- O contrato Xano local usa `manual` como marcador de criação, gera `identity_key` interna e grava os campos externos como nulos; a tabela local declara esses dois campos opcionais. Esse comportamento segue a especificação da change: “manual” identifica o modo de entrada, não um provedor externo persistido.
- Os testes confirmam criação e atualização simuladas da listagem, apresentação sem fonte externa, abertura do resultado em `/obra/{id}` e leitura do detalhe por `GET /media/{id}` usando o ID interno.
- `python -m unittest tests.test_admin tests.test_admin_manual_catalog_contract tests.test_catalog_import_and_report_removal tests.test_media_progressive`: **56 testes aprovados**.
- `.venv` `python -m reflex compile --dry`: **compilação aprovada**.

## Limites desta rodada

- Os testes de criação, listagem e detalhe usam respostas simuladas. Não foi criado registro real, nem feita nova chamada autenticada de leitura ou escrita no Xano.
- A publicação dos contratos `media` e `POST /admin/catalog` e sua leitura posterior estão documentadas em `validation-2026-11-27.md`; nenhum contrato remoto foi alterado nesta sessão.
- A criação, listagem e abertura do detalhe no navegador autenticado permanecem pendentes; tarefas 2.3 e 3.4 continuam abertas.
- Alguns testes exercitaram as falhas de conexão já esperadas dos provedores externos; os casos de fallback passaram. Isso não valida conectividade com esses provedores nem com o Xano.
