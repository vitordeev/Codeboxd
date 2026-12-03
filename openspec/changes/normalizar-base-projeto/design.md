## Context

A reconciliação segue a auditoria e a [reativação das changes](../reativar-pendencias-release/tasks.md).

## Decisions

Usar os checklists ativos como referência para contagens e a documentação histórica como referência para evidências datadas. Registrar a Netlify em espera por decisão do usuário. Preservar as worktrees com alterações e as branches em uso.

## Risks / Trade-offs

A comparação de branches usa referências locais, que podem estar defasadas em relação ao GitHub. Antes de decidir uma integração ou limpar uma branch, conferir o estado remoto, a existência de PRs e o nome da branch visual.
