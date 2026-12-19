## Why

O Codeboxd está publicado (https://codeboxds.netlify.app), mas o visual cresceu por camadas: dois arquivos CSS que se sobrescrevem, duas cores de marca amarelas diferentes, dezenas de tamanhos de fonte e de raios de borda, e textos com padrões diferentes entre telas. Antes de qualquer redesenho, o dono do projeto precisa de um diagnóstico objetivo, em linguagem simples, que diga o que está errado, onde e em que ordem corrigir.

## What Changes

- Diagnóstico somente de leitura de design e UX, por tela, com evidência (arquivo:linha ou captura) e gravidade.
- Medidas objetivas: contraste WCAG dos pares de cor principais, alvos de toque abaixo de 44 px, número de tamanhos de fonte, raios e espaçamentos distintos no CSS, overflow em 390 px.
- Proposta de direção visual (paleta, tipografia, escala de espaçamento e padrão de cards) em tokens, coerente com a skill `frontend-design`.
- Plano de redesenho em etapas pequenas, cada uma uma change futura com escopo e risco, aguardando aprovação.
- Nenhuma alteração de código, CSS, componentes ou configuração do app.

## Capabilities

### New Capabilities

Nenhuma. Esta change só produz documentação (`skip_specs: true`).

### Modified Capabilities

Nenhuma.

## Impact

- Arquivos novos apenas em `openspec/changes/diagnosticar-design-ux/`.
- Capturas de tela do site publicado ficam fora do Git (pasta temporária da sessão), porque podem mostrar dados de membros.
- Telas que exigem login (feed, editor de perfil, mensagens, admin) são avaliadas pelo código, sem conta e sem login.
- Exclusões: implementação do redesenho, testes automatizados, Docker, alterações no Xano ou no deploy.
