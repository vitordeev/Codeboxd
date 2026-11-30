# Validacao da correcao do avatar administrativo

Data: 28/11/2026. Escopo local; sem publicacao Xano.

## Causa encontrada no codigo

- A pagina principal solicita `GET /profiles/{id}` e le `data['profile']['avatar_url']`, mantendo a URL textual.
- O admin solicitava outro endpoint (`GET /admin/me`), esperava `avatar_url` no nivel superior e aplicava `catalog.safe_url`, que remove URLs HTTP. Isso divergia no endpoint, no formato e no tratamento.
- O campo persistido e `profile.avatar_url` (tabela Xano `profile`). O formulario do perfil recebe uma URL; o fluxo Cloudinary localizado no repositorio atende banners/imagens, nao esse campo.
- Nao houve leitura autenticada atual do registro da conta. Nao foi possivel confirmar o valor/protocolo atualmente salvo no perfil real.

## Alteracao e validacao local

- O cabecalho administrativo agora consulta `/profiles/{self.user_id}`, valida que `profile.user_id` e o mesmo da sessao validada e usa `profile.avatar_url` sem sanitizacao adicional, como a pagina principal.
- `python -m unittest tests.test_admin tests.test_admin_manual_catalog_contract`: 40 testes aprovados; o teste cobre URL HTTP e a estrutura aninhada do endpoint de perfil.
- `.venv\\Scripts\\python.exe -m reflex compile --dry`: compilacao aprovada.
- `openspec validate exibir-foto-perfil-no-admin --type change`: aprovado.

## Nao confirmado

- Valor atual do perfil no Xano e resposta remota de `GET /profiles/{id}`.
- Exibicao visual com a conta admin no navegador. A tarefa 2.1 permanece aberta ate validacao visual.
