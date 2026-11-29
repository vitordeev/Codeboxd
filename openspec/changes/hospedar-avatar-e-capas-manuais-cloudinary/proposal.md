## Why

Fotos de perfil e capas de obras manuais ainda podem ser URLs digitadas e apontar para armazenamento/processamento que acrescenta a marca d'agua do Xano. Novos uploads desses dois fluxos precisam usar Cloudinary, mantendo as imagens antigas e as capas dos provedores intactas.

## What Changes

- Adicionar upload autenticado de foto de perfil para Cloudinary e persistir no Xano somente a URL HTTPS retornada.
- Adicionar upload de capa Cloudinary para obras cadastradas manualmente no painel administrativo.
- Exibir fallback seguro quando foto/capa estiver ausente ou a URL falhar.
- Preservar capas/posteres vindos de TMDB, Jikan, Kitsu e Open Library sem reenviá-los.
- Nao migrar imagens existentes. Preparar qualquer mudanca de contrato Xano localmente e aguardar aprovacao antes de publicar.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `user-profile`: upload Cloudinary da foto e fallback de exibicao.
- `admin-catalog-management`: upload Cloudinary de capas para obras manuais.
- `media-catalog`: fallback seguro para capas ausentes ou indisponiveis, preservando URLs dos provedores.

## Impact

Afeta `Codeboxd_main/pages/social.py`, `Codeboxd_main/state/social.py`, `Codeboxd_main/pages/admin.py`, `Codeboxd_main/state/admin.py`, `Codeboxd_main/services/cloudinary_uploads.py`, validacoes locais dos endpoints Xano `PUT /profile`, `POST /admin/catalog` e `PUT /admin/catalog/{id}`, e testes Reflex/Xano. As credenciais continuam somente no `.env` ignorado pelo Git. Nenhuma imagem existente sera alterada ou migrada.
