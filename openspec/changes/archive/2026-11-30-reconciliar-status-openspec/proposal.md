# Proposal

## Why

Os documentos centrais do OpenSpec ainda apresentam estados de 17/11 e 18/11, enquanto a branch atual contém changes e tarefas atualizadas até 30/11. Isso causa divergência sobre o trabalho aberto e dificulta escolher a próxima atividade com base em evidências atuais.

## What Changes

- Atualizar os resumos vigentes dos documentos centrais usando `openspec list --json` e os checklists atuais como fontes verificáveis.
- Registrar separadamente changes em andamento, concluídas e sem tarefas, preservando a distinção entre contagem de tarefas e conclusão do produto.
- Preservar registros históricos datados e explicitar quando evidências remotas, de navegador ou de implantação não foram confirmadas nesta reconciliação.
- Limitar as edições aos documentos centrais; não editar nem reclassificar tarefas ou evidências de changes funcionais existentes.

## Capabilities

### New Capabilities

Nenhuma. Esta change é exclusivamente documental e não introduz comportamento de produto.

### Modified Capabilities

Nenhuma. `skip_specs: true` está definido em `.openspec.yaml`, pois não há alteração de requisitos comportamentais.

## Impact

- Documentos previstos: `openspec/README.md`, `openspec/CONTEXTO.md`, `openspec/PENDENCIAS.md` e `openspec/RELATORIO_STATUS.md`.
- Fonte inicial observada em 30/11/2026 na branch `docs/reconciliar-status-openspec`, baseada em `origin/develop` (`0a5cdc4`): sete changes com checklists somam 58/96 tarefas concluídas e 38 abertas; seis estão em andamento e uma está completa. `gerenciamento-website` aparece sem tarefas.
- A contagem deverá ser revalidada na execução, sem alterar os checklists das changes de imagens (`hospedar-avatar-e-capas-manuais-cloudinary` e `hospedar-imagens-publicacoes-cloudinary`) nem qualquer código, estado, contrato Xano ou dado real.
- Nenhuma dependência, API ou comportamento de execução será alterado.
