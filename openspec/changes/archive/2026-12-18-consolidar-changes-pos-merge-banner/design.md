## Context

A cópia ativa difere da arquivada apenas no `tasks.md` (caixas abertas); proposal, design e delta de spec são os mesmos. A spec `user-profile` da main já contém o requisito "Banner de perfil persistido".

## Decisions

- Remover a cópia ativa com `git rm` em vez de arquivá-la: arquivar de novo duplicaria o requisito na spec e criaria um segundo registro histórico falso.
- Arquivar as três changes completas com `openspec archive --yes`, conferindo depois que nenhuma spec ganhou requisito indevido (as três usam `skip_specs` ou não têm delta).

## Risks / Trade-offs

- Links para o caminho ativo removido quebrariam; procurar e apontar para o caminho arquivado.
