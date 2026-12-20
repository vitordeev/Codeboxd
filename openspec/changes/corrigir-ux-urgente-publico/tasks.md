## 1. Correções

- [x] 1.1 Busca principal sem controle por tecla; teste do campo renderizado (sem `onChange`, com `defaultValue`).
- [x] 1.2 Página 404 própria, registrada em `route="404"`; teste.
- [x] 1.3 "Denunciar obra/perfil" discretos e o de perfil só com login; teste.
- [x] 1.4 Textos de mensagens, acentos e "Enviar denúncia"; teste.
- [x] 1.5 Selo "Built with Reflex" desligado; teste.

## 2. Validação

- [x] 2.1 Suíte completa (1029 OK), `reflex compile` e `reflex export --frontend-only` aprovados. Servidor local imitando a Netlify, em 1440 e 390: 404 em português, sem texto em inglês nem selo; `/obra/123` nunca mostrou a 404 durante o carregamento; digitar "Duna" mantém "Duna". [Evidência](validation/execucao-2026-12-18.md).
- [ ] 2.2 Depois do deploy: no site publicado, conferir a busca digitando "Duna" com o backend real, a 404, `/obra/<id>` aberto direto, o perfil público sem "Denunciar" para visitante e a ausência do selo.
- [ ] 2.3 Conferir a busca à mão num celular real (pedido do diagnóstico).
