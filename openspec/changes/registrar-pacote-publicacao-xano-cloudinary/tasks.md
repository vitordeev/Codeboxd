## 1. Evidências do pacote

- [x] 1.1 Acrescentar em `validation.md` da change arquivada o endpoint `post_image_uploads_id_GET.xs` como pendente de publicação/readback e registrar o risco de `updated_at`; verificar o diff e confirmar que nenhum XanoScript foi alterado.
- [x] 1.2 Incluir checklist numerada com coluna preenchível `feito / divergente`; verificar que contém as dependências, leitura de volta, ativação e reversão em ordem.

## 2. Validação documental

- [x] 2.1 Validar `registrar-pacote-publicacao-xano-cloudinary` e corrigir qualquer erro; `openspec validate registrar-pacote-publicacao-xano-cloudinary --type change` aprovou a change.

## 3. Publicação e ativação autorizadas

- [x] 3.1 Verificar disponibilidade de `XANO_TOKEN` e do CLI sem imprimir valores; `XANO_TOKEN` está ausente mesmo fora do sandbox; o help do CLI funciona fora do sandbox, mas não há credencial autorizada para conectar. Registrar bloqueio antes de qualquer escrita remota.
- [x] 3.2 Com acesso restabelecido, salvar backup remoto fora do repositório e comparar todos os arquivos aplicáveis de `xano/` com workspace 147717, branch v1, grupo Codeboxd. 17/12/2026: token do CLI válido; backup somente leitura salvo fora do repositório e 107 arquivos comparados (59 iguais, 39 divergentes, 9 ausentes). [Evidência](validation/comparacao-xano-2026-12-17.md).
- [x] 3.3 Publicar somente itens ausentes/divergentes com gates false e fazer leitura independente de cada publicação. 17/12/2026: 7 operações publicadas (tabela `post_image_asset`, leitura de reserva e 4 rotas administrativas de limpeza/reconciliação), com correção `elseif` no claim/result; leitura independente sem outros documentos alterados. [Evidência](validation/publicacao-xano-2026-12-17.md).
- [ ] 3.4 Testar claim com asset descartável e validar a comparação de `updated_at` em ms com timestamp Xano; se falhar, não executar limpeza real. 17/12/2026: ainda não executado; nenhuma limpeza real.
- [x] 3.5 Confirmar somente a existência de `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY` e `CLOUDINARY_API_SECRET` no Xano, sem retornar valores. 17/12/2026 (indireta): valores não foram lidos; o post de fumaça passou pela verificação do recurso no Xano, que depende dessas variáveis. [Evidência](validation/publicacao-xano-2026-12-17.md).
- [x] 3.6 Ligar `CLOUDINARY_POST_IMAGES_CONTRACT_READY`, conferir capabilities com uploads false e ligar `CLOUDINARY_UPLOADS_ENABLED` por último. 17/12/2026: os dois gates já estavam ligados antes desta rodada (`uploads_enabled: true`); nada foi alterado no ambiente Xano. [Evidência](validation/publicacao-xano-2026-12-17.md).
- [x] 3.7 Ajustar somente `CLOUDINARY_UPLOADS_ENABLED=true` no `.env` sem exibir/lê-lo, orientar reinício do Reflex e aguardar confirmação do teste no navegador antes de arquivar. 17/12/2026: teste de fumaça aprovado com a flag ligada só no processo de teste. 18/12/2026: o usuário ajustou o `.env` principal (as três flags Cloudinary conferidas por linha, sem ler outros valores), reiniciou o app e confirmou no navegador post com imagem e capa manual servidas pelo Cloudinary. [Evidência](validation/publicacao-xano-2026-12-17.md).
