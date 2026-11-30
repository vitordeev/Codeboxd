# Modelo de prompt para trabalhar no Codeboxd

Copie o bloco abaixo, preencha os campos que se aplicam e envie. Se não souber alguma informação, escreva **“não sei; investigue no projeto”**. Não inclua senhas, tokens, chaves de API ou dados privados.

```text
Quero que você [analise / corrija / implemente] o seguinte no Codeboxd:

## Objetivo
[Descreva o resultado final que quero ver ou conseguir fazer.]

## Fluxo afetado
- Página ou rota: [ex.: /admin/catalog/movies]
- Perfil usado: [visitante / membro / administrador]
- Passos para reproduzir: [1. ... 2. ... 3. ...]
- Resultado atual ou erro literal: [cole a mensagem completa ou descreva o que acontece]
- Resultado esperado: [o que deveria acontecer]

## Ambiente
- Branch: [se souber]
- Execução: [Reflex local / navegador / Xano / outro]
- Endereço aberto no navegador: [URL sem credenciais ou tokens]
- Momento em que ocorreu: [data aproximada e se continua acontecendo]

## Escopo e preservação
- Arquivos, telas ou comportamentos que podem mudar: [liste ou escreva “investigue”]
- Partes que não devem ser alteradas: [liste]
- Há trabalho local de colegas que precisa ser preservado? [sim / não / não sei]

## Integrações e autorização
- O problema envolve Xano, TMDB, Kitsu, Open Library, Cloudinary ou outro serviço? [qual / não sei]
- Ambiente remoto permitido: [nenhum / homologação / produção]
- Ações externas autorizadas: [somente leitura / publicar contrato / criar dado descartável / outra ação]
- Se houver mutação remota, dado real ou exclusão, pare antes dela e mostre o plano e o alvo exato para minha aprovação.

## Restrições
- Manter execução local com `.venv`, sem Docker.
- Não fazer deploy, push, merge ou commit, a menos que eu autorize nesta solicitação.
- Preservar rotas, layout e funcionalidades fora do escopo descrito.
- Não expor nem copiar segredos para logs, documentação ou respostas.

## Validação e conclusão
- Critérios que definem “feito”: [lista observável]
- Testes ou ambientes que devo validar manualmente: [se houver]
- Pode executar testes pertinentes? [sim / não; especifique]

Antes de editar, confira o Git e o OpenSpec, leia a change ativa relacionada e preserve alterações preexistentes. Se nenhuma change cobrir este trabalho, prepare uma nova change OpenSpec antes de implementar. Ao concluir, informe os arquivos alterados, o que foi validado localmente, em simulação, no serviço remoto e no navegador, separadamente. Deixe explícito o que não pôde ser confirmado e o que precisa da minha ajuda.
```
