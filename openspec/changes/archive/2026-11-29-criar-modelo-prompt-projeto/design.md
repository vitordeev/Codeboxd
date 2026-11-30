## Context

O repositório já contém um README de uso, documentação de arquitetura e histórico OpenSpec. O novo documento será um modelo de pedido, não uma fonte substituta para esses materiais; ele deve pedir contexto específico da tarefa e orientar a verificação de evidências sem presumir acesso ao Xano ou ao navegador.

## Goals / Non-Goals

**Goals:**
- Fornecer um texto em português que o usuário possa copiar e preencher para uma nova solicitação.
- Tornar explícitos objetivo, fluxo, ambiente, restrições, permissões para ações externas e critérios de aceite.

**Non-Goals:**
- Automatizar a análise, alterar código ou criar um novo fluxo de trabalho fora do OpenSpec.
- Repetir o histórico completo do projeto ou inserir credenciais e dados privados.

## Decisions

- Salvar o modelo em `docs/PROMPT_PARA_TRABALHAR_NO_CODEBOXD.md`, junto das orientações do projeto. Um Markdown independente é fácil de localizar, copiar e revisar.
- Usar campos entre colchetes para informações que mudam por tarefa e incluir limites de segurança/OpenSpec como instruções fixas.
- Registrar no próprio prompt que validações devem ser descritas por camada (local, simulada, remota e navegador), evitando tratar uma como prova da outra.

## Risks / Trade-offs

- Um modelo muito longo pode desestimular o preenchimento → manter os campos concisos e permitir “não se aplica”.
- Detalhes do projeto podem envelhecer → priorizar campos para a tarefa atual e apontar para os arquivos centrais, em vez de copiar inventários extensos.
