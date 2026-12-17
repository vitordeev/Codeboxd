## Why

A suíte reproduz regressões locais na preparação de homologação, no teste de moderação e na recuperação da primeira página de séries.

## What Changes

- Excluir `admin_catalog_POST.xs` e `admin_catalog_id_PUT.xs` do pacote isolado, preservando a proteção contra referências ao ambiente.
- Cobrir os seis alvos de denúncia e a preservação da avaliação na criação do report.
- Substituir a coleção provisória de séries quando a primeira página for recuperada com sucesso.

## Capabilities

### Modified Capabilities

- `media-discovery`: recuperação da primeira página de séries.

## Impact

A divergência remota das duas rotas administrativas, sua publicação e a ativação de flags estão fora do escopo. Os contratos Xano existentes são preservados.
