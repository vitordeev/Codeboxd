## Context

Veja `proposal.md`. Na `develop`, o formulário ainda trata a fonte como texto e exige ID; o endpoint Xano publicado e a tabela configurada também exigem identidade externa. A inspeção remota somente de leitura confirmou essa divergência no workspace configurado.

## Goals / Non-Goals

**Goals:** permitir cadastro manual na cópia `develop` que o usuário executa, manter obras externas funcionando, aplicar o contrato na tabela e endpoint Xano correspondentes e validar uma inclusão descartável.

**Non-Goals:** alterar outros endpoints, tabelas, variáveis, contas ou obras existentes; importar automaticamente metadados; usar outro workspace ou branch sem confirmação do destino encontrado.

## Decisions

1. A tela usa o rótulo “Manual” e oculta o campo de ID nesse modo. As opções de provedor permanecem separadas.
2. A interface envia `external_source: "manual"` como marcador de transporte. O endpoint grava `external_source` e `external_id` como nulos e cria uma `identity_key` `manual:<tipo>:<uuid>`.
3. A identidade externa nula não muda navegação: obras salvas são consultadas pelo ID numérico. A lógica de recomendações e outros enriquecimentos retorna vazio para registros manuais.
4. A publicação remota começa por leitura do workspace/branch, backup dos dois contratos, validação do escopo e dry-run. Só publicar se as operações forem exatamente a alteração da tabela `media` e do endpoint `POST /admin/catalog`, sem exclusões, variáveis ou registros.
5. Antes de criar uma obra de teste, verificar o endpoint publicado e usar título único. Registrar o ID retornado, conferir leitura e remover apenas essa obra pelo fluxo administrativo existente. Não repetir uma escrita cujo resultado seja incerto.

## Risks / Trade-offs

- [A tabela publicada ainda exige identidade externa] → Publicar e ler de volta a nulabilidade antes do cadastro manual.
- [O workspace/branch configurado pode não ser o pretendido] → Parar se pré-voo não identificar o alvo com segurança; nunca escolher produção ou outra branch por suposição.
- [O arquivo local da tabela também declara `moderation_hidden`, ausente no contrato remoto consultado] → Não incluir essa divergência nesta publicação; montar o delta da tabela a partir do contrato remoto e alterar somente a nulabilidade externa.
- [Um POST de teste pode ter resultado incerto] → Não repetir automaticamente; consultar pelo título e identidade retornada antes de qualquer nova ação.
- [Script Xano pode divergir da validação local] → Exigir dry-run sem avisos e leitura de volta antes de teste de criação.

## Migration Plan

1. Implementar a interface, validações locais, tabela e endpoint na `develop`.
2. Executar testes, compile e OpenSpec.
3. Ler o destino Xano configurado e comparar os dois contratos. Fazer backup privado e dry-run somente depois de confirmar que o workspace e branch correspondem.
4. Publicar apenas os dois contratos se o dry-run corresponder exatamente ao escopo. Ler os contratos após publicação.
5. Testar a inclusão manual com uma obra descartável e remover somente esse registro identificado. Registrar resultado e limites.

## Rollback

Se a prévia ou leitura pós-publicação divergir, não prosseguir com o cadastro descartável. Restaurar somente os dois contratos a partir do backup verificado. A alteração de nulabilidade não muda registros existentes.
