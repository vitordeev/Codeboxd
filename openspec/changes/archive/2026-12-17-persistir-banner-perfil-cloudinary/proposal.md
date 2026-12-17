## Why

O aceite de 17/12/2026 mostrou que o banner de perfil não é salvo de verdade. A tabela `profile` publicada no Xano não tem `banner_url`, `GET /profiles/{user_id}` não devolve o campo, e o upload grava o arquivo no disco do servidor Reflex, que não é persistente em produção. Sem essa correção não dá para publicar o recurso nem concluir `corrigir-imagens-feed-banner-perfil` 1.3.

## What Changes

- Hospedar o banner no Cloudinary, com o mesmo adaptador e as mesmas salvaguardas do avatar (`upload_profile_image`, com um prefixo de banner), atrás do flag `CLOUDINARY_PROFILE_IMAGES_ENABLED`.
- Publicar no Xano, após backup, prévia e aprovação do usuário, a coluna `banner_url` na tabela `profile` e as versões de `PUT /profile` e `GET /profiles/{user_id}` que gravam e devolvem o campo.
- Permitir remover o banner no editor de perfil.
- Manter a exibição de banners locais legados apenas como fallback de leitura.

## Capabilities

### New Capabilities

### Modified Capabilities

- `user-profile`: o banner passa a ser persistido e servido por hospedagem externa.

## Impact

`Codeboxd_main/state/social.py`, `Codeboxd_main/pages/social.py`, `Codeboxd_main/services/cloudinary_uploads.py`, testes de perfil e contratos `xano/table/profile.xs`, `xano/api/codeboxd/profile_PUT.xs` e o GET de perfis. Há escrita remota no Xano, sujeita a aprovação específica.
