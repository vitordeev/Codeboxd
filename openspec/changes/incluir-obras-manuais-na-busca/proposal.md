# Proposal

## Why

Obras cadastradas manualmente ficam persistidas no catálogo do Xano, mas a busca da página inicial consulta principalmente provedores externos e uma amostra local limitada. Por isso, títulos existentes no Codeboxd, como “homi arania”, podem não aparecer mesmo quando foram cadastrados no catálogo.

## What Changes

- Incluir títulos já persistidos no catálogo local nos resultados da busca da página inicial, junto dos resultados dos provedores.
- Permitir que a consulta pública de mídia filtre títulos por texto e página, sem baixar o catálogo inteiro para o cliente.
- Mesclar resultados locais e externos por identidade, manter a relevância dos títulos e preservar resultados locais quando um provedor falhar.
- Registrar publicação do contrato Xano como etapa remota separada, sujeita a aprovação específica; código local não comprova que o serviço remoto foi atualizado.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `media-discovery`: incluir obras já persistidas no catálogo local na busca textual da página inicial.

## Impact

Afeta `SocialState` e a busca da página inicial em `Codeboxd_main`, o contrato local `xano/api/codeboxd/media_GET.xs`, testes e a especificação `media-discovery`. A implantação remota do contrato Xano fica separada e não será presumida a partir da implementação local.
