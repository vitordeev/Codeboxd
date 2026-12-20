## Why

O diagnóstico de design de 18/12/2026 (`diagnosticar-design-ux`, etapa R0) achou defeitos visíveis para qualquer visitante, e o usuário aprovou corrigi-los primeiro:

- A busca principal perdia letras durante a digitação ("Duna" virava "ua"). O campo fazia uma ida e volta ao servidor a cada tecla.
- A página 404 era branca, em inglês e sem saída.
- "Denunciar perfil" e "Denunciar obra" usavam o botão amarelo principal, e o de perfil aparecia até para visitantes.
- As mensagens ainda diziam "quem você segue e te segue", mas desde 18/12 qualquer membro pode conversar.
- Havia textos sem acento no criador de post e na ficha da obra, e o diálogo de denúncia dos posts dizia "Enviar report".
- O selo fixo "Built with Reflex" cobria conteúdo no celular, inclusive o ícone de mostrar senha.

## What Changes

- O campo da busca principal deixa de ser controlado pelo servidor: o termo é lido no envio do formulário.
- Nova página 404 em português, com o visual do site, o mascote e os links "Ir para o início" e "Buscar uma obra".
- "Denunciar" vira um botão discreto, e no perfil só aparece para quem está logado.
- Textos de mensagens atualizados, acentos corrigidos e "Enviar denúncia" em todos os diálogos de denúncia.
- `show_built_with_reflex=False` no `rxconfig.py`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `media-discovery`: o campo de busca não perde caracteres.
- `page-loading`: página 404 própria.

## Impact

Arquivos: `pages/social.py`, `pages/messages.py`, `Codeboxd_main.py`, `rxconfig.py`, `assets/codeboxd.css` e testes. Sem mudança no Xano. Layout, tokens e cards ficam para as etapas R1–R8, que aguardam aprovação.
