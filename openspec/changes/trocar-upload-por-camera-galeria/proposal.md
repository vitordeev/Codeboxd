## Why

Em 18/12/2026 o usuário lembrou que o Codeboxd também será usado no celular e pediu para trocar as áreas quadradas de "arraste ou clique para enviar" por opções diretas de **tirar foto** (câmera) ou **escolher da galeria**.

## What Changes

- Substituir as cinco áreas de upload (imagem do post, foto de perfil, banner, capa manual no cadastro e na edição de obra do admin) pelo componente `image_picker` com dois botões: "Tirar foto" (abre a câmera no celular via `capture`) e "Galeria". No computador, "Tirar foto" abre o seletor de arquivos.
- Manter tipos aceitos, limite de tamanho, fluxo de preparação e envio ao Cloudinary de cada tela; mudar só a forma de escolher a imagem.
- O anexo de fotos nas mensagens já nasce nesse formato em `enviar-fotos-mensagens`.

## Capabilities

### New Capabilities

### Modified Capabilities

## Impact

`Codeboxd_main/pages/social.py`, `Codeboxd_main/pages/admin.py`, `assets/codeboxd.css` e testes. Sem mudança no Xano nem nas regras de upload.
