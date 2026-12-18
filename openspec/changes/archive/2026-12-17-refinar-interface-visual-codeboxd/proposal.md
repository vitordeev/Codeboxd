# Proposal

## Why

A aplicação tem identidade escura e amarela, mas os padrões visuais e a hierarquia variam entre descoberta, telas sociais, conta e administração. Uma evolução visual gradual pode melhorar consistência e leitura sem alterar as funcionalidades nem os fluxos já validados.

## What Changes

- Consolidar estilos visuais para tipografia, cores semânticas, espaçamento, superfícies, foco e estados responsivos, preservando a identidade Codeboxd.
- Aplicar a linguagem visual por etapas às telas existentes: Home/catálogo; feed, perfil e listas; conta e administração.
- Preferir CSS isolado e alterações mínimas de marcação, sem reformatar arquivos compartilhados em massa.
- Manter comportamento de navegação, controles, formulários, rotas e dados; qualquer necessidade de alteração funcional fica fora desta change.
- Validar visualmente cada etapa nos tamanhos desktop e celular, preservando fallback e origem de imagens e o arraste das prateleiras.

## Capabilities

### New Capabilities

Nenhuma. O escopo muda apenas apresentação visual, sem comportamento novo observável.

### Modified Capabilities

Nenhuma. `skip_specs: true` está definido em `.openspec.yaml`; requisitos funcionais existentes permanecem inalterados.

## Impact

- Estilo: novo `assets/codeboxd-visual.css`, carregado com alteração mínima em `Codeboxd_main/pages/login.py`.
- Marcação visual, somente quando necessária: `Codeboxd_main/pages/social.py`, `Codeboxd_main/pages/admin.py` e `Codeboxd_main/pages/account.py`.
- OpenSpec: esta change e suas evidências; a change arquivada `modernizar-ui-ux-codeboxd` e as changes de imagens permanecem intactas.
- Fora do escopo: `state/`, upload/Cloudinary, origem/validação/fallback de imagens, contratos/endpoints Xano, lógica de cadastro/edição/exclusão/reports, `assets/catalog-rail-drag.js` e alterações comportamentais das prateleiras.
