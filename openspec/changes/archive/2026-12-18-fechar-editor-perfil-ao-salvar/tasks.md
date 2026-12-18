## 1. Implementação

- [x] 1.1 Tornar o diálogo "Editar perfil" controlado por `profile_editor_open` e fechar após `PUT /profile` bem-sucedido, mantendo aberto em erro. 18/12/2026: `set_profile_editor_open` (limpa a mensagem ao abrir) e `profile_editor_open=False` só no ramo de sucesso de `save_profile`; diálogo com `open`/`on_open_change`.
- [x] 1.2 Cobrir com testes unitários (sucesso fecha; erro de validação e falha da API mantêm aberto; reabrir limpa a mensagem). 18/12/2026: `tests/test_profile_editor_close.py`, 5 testes; com `test_profile_banner`, 33 OK.

## 2. Validação

- [x] 2.1 Rodar a suíte completa (`python -m unittest discover -s tests`) e registrar o resultado. 18/12/2026: 850 testes com as flags Cloudinary forçadas para `false` no processo; somente as 6 falhas preexistentes de busca (`test_discovery` ×5 subtestes, `test_home_background` ×1), tratadas em `incluir-obras-manuais-na-busca`. Limitação: com o `.env` local ligando `CLOUDINARY_UPLOADS_ENABLED`, 3 testes de upload de post (`test_feed_list_workflows`, `test_feed_navigation_performance` ×2) falham por dependerem do ambiente, sem relação com esta change.
- [x] 2.2 Confirmar no navegador que o diálogo fecha após salvar. 18/12/2026: o usuário confirmou no app desta branch (modo dev, `localhost:3030`, Xano real) que o diálogo fecha ao salvar o perfil; banner Cloudinary também confirmado na mesma sessão.
