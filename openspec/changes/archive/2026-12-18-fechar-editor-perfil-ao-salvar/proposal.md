## Why

No aceite do banner Cloudinary (18/12/2026), o usuário pediu que o diálogo "Editar perfil" feche sozinho depois de um salvamento bem-sucedido. Hoje ele permanece aberto com a mensagem "Perfil atualizado.", obrigando a fechar manualmente para ver o resultado.

## What Changes

- O diálogo "Editar perfil" passa a ser controlado pelo estado (`profile_editor_open`).
- Após `PUT /profile` bem-sucedido, o diálogo fecha automaticamente e o perfil atualizado fica visível.
- Em erro de validação ou falha da API, o diálogo continua aberto com a mensagem de erro e os dados preparados.
- Ao reabrir, a mensagem anterior é limpa.

## Capabilities

### New Capabilities

### Modified Capabilities
- `user-profile`: o editor de perfil fecha após salvar com sucesso.

## Impact

- `Codeboxd_main/state/social.py`, `Codeboxd_main/pages/social.py`, `tests/test_profile_banner.py`.
- Sem mudança no Xano nem no Cloudinary.
