## 1. Aplicação

- [ ] 1.1 Enviar o banner ao Cloudinary com o adaptador de imagens de perfil, sem gravar em disco; cobrir tipos, tamanho, flag desligado e falha do provedor com testes.
- [ ] 1.2 Adicionar a remoção do banner no editor de perfil e o estado de pré-visualização, seguindo o fluxo do avatar; testes de estado.
- [ ] 1.3 Manter `profile_banner_src` para URLs locais legadas apenas na exibição; testes existentes passando.

## 2. Xano

- [ ] 2.1 Atualizar os contratos no repositório (`profile.xs`, `profile_PUT.xs` e o GET de perfis) de forma aditiva; validar sintaxe e testes de contrato.
- [ ] 2.2 Fazer backup e prévia limitada à coluna e aos dois endpoints; obter aprovação específica do usuário.
- [ ] 2.3 Publicar e confirmar por leitura independente a coluna `banner_url`, a gravação no `PUT` e a devolução no `GET`.

## 3. Validação

- [ ] 3.1 Rodar a suíte local, `reflex compile --dry`, `git diff --check` e `openspec validate`.
- [ ] 3.2 Aceitar em navegador, com Xano real: enviar, recarregar, ver como visitante, remover e restaurar o estado original da conta usada.
