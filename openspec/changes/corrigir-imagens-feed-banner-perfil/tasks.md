## Implementação e aceite
- [x] 1.1 Recuperar e enquadrar o banner de perfil no Reflex.
- [x] 1.2 Executar regressões locais e compilar.
- [ ] 1.3 Confirmar exibição no navegador com o Xano real.

## Evidências locais

- Suíte completa: 818 testes, zero falhas e erros. Testes direcionados: 68 aprovados. Reflex compile --dry e pip check passaram. OpenSpec 37/37.
- Arquivo de banner existente respondeu HTTP 200 e image/png nas portas locais 8000 e 8030. As rotas /feed e /conta responderam HTTP 200 na porta 3000.
- Fotos de posts legados continuam no Xano. Banners continuam no diretório de uploads do Reflex. Nenhuma publicação de contrato, ativação de flag ou escrita remota realizada. Exibição autenticada com dados reais segue pendente.

Revis?o de escopo: usu?rio solicitou apenas o banner. Altera??es locais de feed e respectivos testes foram revertidos. Os resultados acima s?o da rodada anterior.

Validação após restringir ao banner: quatro testes de perfil aprovados, Reflex compilou, OpenSpec 37/37. GET direto de um banner existente retornou HTTP 200 image/png na porta 8030. Confirmação no perfil autenticado permanece pendente.
