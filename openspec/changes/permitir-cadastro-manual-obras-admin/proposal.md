## Why

O painel administrativo atualmente exige um provedor e um identificador externo para cadastrar qualquer obra. Isso impede a inclusão manual e faz com que a tela da branch `develop` recuse o valor `manual`.

## What Changes

- Adicionar um modo explícito de cadastro manual no formulário administrativo, sem exigir ID externo.
- Permitir identidade externa nula no registro de mídia e gerar uma identidade interna exclusiva para cada obra manual.
- Atualizar o endpoint administrativo Xano preservando autenticação, validação administrativa e os fluxos existentes dos provedores.
- Publicar apenas a tabela `media` e o endpoint `POST /admin/catalog`, depois de confirmar o workspace/branch e validar a prévia Xano.
- Validar o cadastro com uma obra de teste identificada e removê-la após a verificação, sem tocar em outros dados.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `admin-catalog-management`: permitir cadastro administrativo manual sem fonte externa.
- `data-media-storage`: permitir campos de identidade externa ausentes em obras manuais, mantendo identidade interna única.

## Impact

Afeta o formulário e estado Reflex do catálogo administrativo, `xano/table/media.xs`, o endpoint Xano `POST /admin/catalog`, testes e documentação OpenSpec. A publicação Xano fica limitada aos dois contratos listados; nenhum outro endpoint, variável, tabela ou registro existente será alterado.
