# Design

## Context

Ver `proposal.md` para a motivação. No branch-base `origin/develop` (`0a5cdc4`), os quatro documentos-alvo ainda exibem datas e números anteriores a 18/11, enquanto `openspec list --json` apresenta sete changes com checklists: 58/96 tarefas concluídas, 38 abertas; seis changes em andamento e uma completa. `gerenciamento-website` aparece sem tarefas.

O histórico datado deve continuar preservado. A change é documental; não altera especificações de comportamento, aplicação, contratos Xano ou evidências de changes funcionais.

## Goals / Non-Goals

**Goals:**

- Apresentar um estado atual datado e rastreável, com sua branch/base de referência.
- Usar uma fonte canônica para a contagem geral e links para os checklists originais.
- Distinguir status documental de aceites funcionais e validações locais, remotas, de navegador ou implantação.

**Non-Goals:**

- Recalcular conclusão do produto como porcentagem ou declarar entregas a partir de planejamento/simulação.
- Reescrever registros históricos ou editar checklists, evidências e artefatos das changes de produto.
- Alterar as changes `hospedar-avatar-e-capas-manuais-cloudinary` e `hospedar-imagens-publicacoes-cloudinary`, código, estados, contratos Xano, dados ou configuração de execução.

## Decisions

1. `openspec/README.md` será a referência única para o quadro detalhado do estado atual. A contagem será atualizada a partir de `openspec list --json` e conferida nos checklists; os demais documentos terão resumos datados e links para esse quadro, em vez de manter tabelas independentes.
2. `openspec/CONTEXTO.md`, `openspec/PENDENCIAS.md` e `openspec/RELATORIO_STATUS.md` terão somente suas seções de estado vigente atualizadas. Registros anteriores serão mantidos como históricos, para preservar evidências e a cronologia.
3. O quadro apresentará contagens por change e total, incluindo a change completa e separando a change sem tarefas. Não inferirá aceite integrado, publicação ou conclusão funcional a partir de caixas marcadas.
4. A execução atualizará a base com `git fetch` e registrará a referência/commit usados; se o estado mudar antes da edição, prevalecerão os dados atuais, não os números deste planejamento.

## Risks / Trade-offs

- [As tarefas podem mudar entre planejamento e edição] → Reexecutar `openspec list --json` e conferir as caixas dos checklists no momento da atualização.
- [Um total agregado pode ser confundido com progresso do produto] → Rotular explicitamente o total como contagem de tarefas OpenSpec, sem tratá-lo como percentual de conclusão.
- [Resumo duplicado pode voltar a divergir] → Manter o detalhamento somente no README e usar referências nos demais documentos.
- [Uma correção pode apagar contexto histórico] → Editar apenas os blocos vigentes e preservar entradas com datas e evidências anteriores.

## Migration Plan

Não há migração técnica. Aplicar alterações documentais pequenas nos quatro arquivos previstos. Em caso de divergência, reverter somente os hunks desta change e manter os registros históricos intactos.
