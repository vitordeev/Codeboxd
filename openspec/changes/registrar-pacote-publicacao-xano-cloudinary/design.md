## Context

Consulte `proposal.md`. A change original do Cloudinary está arquivada; esta atualização deve ser um adendo datado, preservando os recibos e as evidências anteriores.

## Goals / Non-Goals

**Goals:** corrigir a lista de contratos pendentes, explicitar o risco de `updated_at`, entregar uma checklist manual preenchível e concluir a publicação/readback/ativação autorizada quando o acesso ao Xano estiver disponível.

**Non-Goals:** modificar a lógica XanoScript, executar limpeza real ou Cloudinary destroy, mostrar/ler `.env`, revelar valores secretos, ou arquivar antes da confirmação do teste do usuário.

## Decisions

- Acrescentar o registro a `validation.md` da change arquivada sem reescrever as seções históricas.
- Incluir `post_image_uploads_id_GET.xs` entre os itens cujo estado remoto precisa de publicação/readback confirmado.
- Manter a aceitação do timestamp como risco aberto até o teste manual solicitado; nenhuma limpeza real deve ocorrer se a comparação falhar.
- Colocar cada verificação de publicação em uma linha numerada da checklist, deixando a coluna `feito / divergente` vazia para preenchimento do usuário.
- Usar `XANO_TOKEN` somente em memória para backup/readback/publicação e confirmar existência de nomes de variáveis sem recuperar valores.
- Manter ambos os gates fechados até contratos e teste do claim estarem confirmados; ligar o gate global de uploads por último.

## Risks / Trade-offs

- A documentação não comprova estado remoto atual. A checklist orienta leitura de volta; divergências devem interromper a ativação.
- A comparação de milissegundos com timestamp pode ser rejeitada pelo Xano; o teste usa somente asset descartável e não autoriza limpeza real.
- Sem `XANO_TOKEN` disponível e sem CLI operacional, qualquer mutação remota fica bloqueada; não simular publicação nem presumir estado das flags.
