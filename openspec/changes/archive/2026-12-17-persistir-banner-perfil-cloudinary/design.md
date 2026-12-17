## Context

Diagnóstico de 17/12/2026 registrado em `corrigir-imagens-feed-banner-perfil`. O avatar já usa o Cloudinary, com verificação de assinatura e o flag `CLOUDINARY_PROFILE_IMAGES_ENABLED`, e foi aceito em navegador na mesma data. O token da Metadata API do Xano em `~/.xano/credentials.yaml` está válido.

## Goals / Non-Goals

**Goals:** banner persistido no Xano, servido pelo Cloudinary, sobrevivendo a deploys; remoção pelo próprio dono.

**Non-Goals:** migrar automaticamente os arquivos locais legados; recortar ou editar a imagem.

## Decisions

- Reusar o fluxo do avatar ("preparar" no editor e enviar ao salvar) com o `public_id` `codeboxd/banners/u{id}/{uuid}`, limite de 5 MB e os mesmos tipos aceitos.
- A publicação no Xano segue o roteiro das changes anteriores: backup da Metadata API fora do repositório, prévia limitada a 3 objetos (coluna e dois endpoints), aprovação do usuário, publicação e leitura independente.
- `profile_banner_src` continua aceitando URLs locais legadas só para exibição. Novos uploads nunca gravam em disco.

## Risks / Trade-offs

- Alterar `GET /profiles/{user_id}` afeta todas as telas de perfil. Mitigação: mudança aditiva (só acrescenta o campo) e testes de contrato.
- Banners locais existentes deixam de aparecer em produção. Mitigação: o dono reenvia; documentar.
