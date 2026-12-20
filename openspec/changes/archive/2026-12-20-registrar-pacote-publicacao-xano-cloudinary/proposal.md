## Why

A revisão do pacote Cloudinary identificou que o endpoint `post_image_uploads_id_GET.xs` também precisa constar entre os contratos pendentes de publicação/readback. A reconciliação ainda depende de confirmar no próprio Xano a comparação entre `updated_at` em milissegundos e o timestamp armazenado.

## What Changes

- Acrescentar uma atualização documental datada à evidência arquivada da change Cloudinary, sem substituir os registros anteriores.
- Registrar a pendência de `post_image_uploads_id_GET.xs` e o risco de tipo em `updated_at`.
- Preparar uma checklist numerada para publicação manual, com coluna para marcar `feito / divergente`.
- Executar, quando houver acesso operacional, backup remoto, comparação, publicação/readback individual, teste do claim, confirmação de existência das variáveis Xano e ativação controlada dos gates.
- Preparar a flag local de upload e roteiro de smoke test; manter a change aberta até o usuário confirmar o resultado no navegador.

## Capabilities

Esta é uma atualização documental e de rastreabilidade; não altera comportamento do produto. As specs foram dispensadas com `skip_specs: true`.

## Impact

Afeta a evidência OpenSpec e, quando executada, contratos/flags do workspace Xano 147717/v1 e a variável local `CLOUDINARY_UPLOADS_ENABLED`. Não inclui alteração da lógica dos endpoints nem leitura de `.env`; a execução precisa de `XANO_TOKEN` disponível no processo.
