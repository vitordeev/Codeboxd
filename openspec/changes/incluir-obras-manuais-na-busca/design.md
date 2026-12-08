# Design

## Context

`SocialState.search` consulta TMDB, Kitsu e Open Library em paralelo. Os registros de mídia locais só entram quando estão na página já carregada em `_media` ou quando todos os provedores apresentam erro, caso em que o código tenta apenas uma página pequena de `/media`. `GET /media` hoje aceita identidade e paginação, sem filtro textual. Obras manuais não pertencem aos provedores externos e podem ficar fora dessa amostra.

## Goals / Non-Goals

**Goals:** pesquisar no catálogo persistido por título sem transferir todas as obras ao navegador; combinar resultados locais com os externos, deduplicar identidades e preservar a paginação e o feedback parcial.

**Non-Goals:** alterar cadastro manual, detalhe da obra, provedores externos, ordenação editorial de prateleiras, visibilidade de obras ocultas ou publicar contratos Xano sem aprovação específica.

## Decisions

- Adicionar um parâmetro opcional de busca textual ao `GET /media`, mantendo a rota pública, a resposta em lista, o filtro de identidade, a exclusão de `moderation_hidden` e a paginação existentes. Um endpoint novo duplicaria a leitura pública já disponível.
- Filtrar no servidor antes de paginar. Buscar páginas amplas no cliente foi rejeitado porque multiplicaria leituras e baixaria registros sem relação com a consulta.
- Executar a busca local em paralelo com os provedores e mesclar pelos `identity_key`. A classificação existente continua decidindo a relevância e a ordem final.
- Manter posição de paginação local separada da paginação dos provedores. Uma falha Xano não apaga resultados externos; uma falha de provedor não descarta obras locais. Os avisos de cada origem permanecem identificáveis.
- O contrato Xano local será preparado e validado junto do código. Publicação no workspace remoto e aceite final no navegador ficam em tarefas separadas e exigem aprovação/destino confirmados.

## Risks / Trade-offs

- **Filtro textual do Xano divergir da relevância no cliente** → consultar candidatos por título no servidor e reaplicar `title_score` no cliente; cobrir correspondência e exclusão de obras ocultas na validação do contrato.
- **Busca local retornar muitos resultados** → filtrar antes da paginação e carregar páginas de forma independente, sem enumerar o catálogo inteiro.
- **Contrato local não estar publicado no serviço usado pelo app** → manter a integração remota explicitamente pendente até prévia, aprovação e leitura de volta.

## Migration Plan

1. Atualizar o contrato local `GET /media` com filtro textual opcional e integrar sua paginação à busca da home.
2. Validar código e contrato local com evidências separadas, sem alterar dados remotos.
3. Confirmar o workspace/branch configurados e preparar prévia limitada ao endpoint `GET /media`; publicar somente após aprovação específica.
4. Verificar o contrato publicado por leitura e pesquisar no navegador uma obra manual existente.

Rollback local: remover o parâmetro de busca do cliente e restaurar `media_GET.xs` anterior. Rollback remoto, se necessário, exige aprovação específica e restauração apenas do endpoint confirmado no backup.
