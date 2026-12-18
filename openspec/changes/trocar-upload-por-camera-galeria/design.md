## Context

As telas usam `rx.upload` (react-dropzone) com uma área clicável e arrastável. No celular, arrastar não existe e a área ocupa espaço. O componente `Codeboxd_main/components/image_picker.py`, criado em `enviar-fotos-mensagens`, mantém o `rx.upload` oculto e expõe dois botões que acionam o input de arquivo, ligando ou desligando o atributo `capture`.

## Decisions

- Reusar `image_picker` em todas as telas, com o mesmo `upload_id` de hoje, para não mexer nos handlers de preparação.
- Arrastar deixa de existir; a escolha é sempre pelos botões (decisão do usuário).
- O nome do arquivo selecionado e os botões de remover/manter continuam como estão.

## Risks / Trade-offs

- `capture` é respeitado por navegadores móveis; no computador não tem efeito. Navegadores que ignoram `capture` mostram o seletor normal, sem prejuízo.
