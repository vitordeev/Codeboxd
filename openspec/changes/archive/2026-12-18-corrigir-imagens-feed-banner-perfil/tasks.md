## Implementação e aceite
- [x] 1.1 Recuperar e enquadrar o banner de perfil no Reflex.
- [x] 1.2 Executar regressões locais e compilar.
- [x] 1.3 Confirmar exibição no navegador com o Xano real. 18/12/2026: concluída com a persistência entregue em [persistir-banner-perfil-cloudinary](../archive/2026-12-17-persistir-banner-perfil-cloudinary/tasks.md); ver "Aceite final" abaixo.

## Evidências locais

- Suíte completa: 818 testes, zero falhas e erros. Testes direcionados: 68 aprovados. Reflex compile --dry e pip check passaram. OpenSpec 37/37.
- Arquivo de banner existente respondeu HTTP 200 e image/png nas portas locais 8000 e 8030. As rotas /feed e /conta responderam HTTP 200 na porta 3000.
- Fotos de posts legados continuam no Xano. Banners continuam no diretório de uploads do Reflex. Nenhuma publicação de contrato, ativação de flag ou escrita remota realizada. Exibição autenticada com dados reais segue pendente.

Revis?o de escopo: usu?rio solicitou apenas o banner. Altera??es locais de feed e respectivos testes foram revertidos. Os resultados acima s?o da rodada anterior.

Validação após restringir ao banner: quatro testes de perfil aprovados, Reflex compilou, OpenSpec 37/37. GET direto de um banner existente retornou HTTP 200 image/png na porta 8030. Confirmação no perfil autenticado permanece pendente.

## Diagnóstico com Xano real — 17/12/2026

- A Metadata API mostrou a tabela `profile` publicada sem a coluna `banner_url` (`id`, `created_at`, `user_id`, `username`, `display_name`, `bio`, `avatar_url`), e `GET /profiles/{user_id}` não devolve esse campo. O contrato do repositório (`xano/table/profile.xs` e `xano/api/codeboxd/profile_PUT.xs`) nunca foi publicado.
- O upload grava o arquivo em `uploaded_files/profiles/...` no servidor Reflex e envia uma URL desse servidor. Num host de produção, o disco não é persistente.
- Por isso o aceite 1.3 não pode ser concluído só com a correção de exibição. Nenhum upload de banner foi feito nesta rodada. A persistência real foi planejada em `persistir-banner-perfil-cloudinary`; esta tarefa continua aberta até lá.

## Aceite final — 17 e 18/12/2026

- 17/12/2026: no app da branch do banner com Xano real, o banner enviado ao Cloudinary apareceu no perfil autenticado, persistiu após recarregar e foi exibido a um visitante anônimo em `/perfil/<id>`; a remoção voltou ao fundo padrão e o perfil foi restaurado ao estado anterior.
- 18/12/2026: o usuário repetiu o teste no próprio navegador (modo dev, `localhost:3030`, Xano real) e confirmou banner exibido e salvamento do perfil.
- Banners legados gravados em disco seguem exibidos por `profile_banner_src` quando o arquivo existe; novos banners usam apenas Cloudinary.
