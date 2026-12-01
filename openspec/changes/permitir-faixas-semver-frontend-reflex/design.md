# Design

## Context

Ver `proposal.md` para a motivação. O diff local mantém os mesmos 13 pacotes e registra constraints `^` no manifesto. A comparação atual confirmou que os constraints da raiz em `package-lock.json` correspondem ao manifesto. A alteração já existia antes da tarefa de publicação e não foi reproduzida por uma instalação nesta rodada.

## Goals / Non-Goals

**Goals:** registrar o estado do manifesto e sua relação com o lockfile, sem misturar essa mudança ao trabalho visual.

**Non-Goals:** atualizar pacotes, regenerar lockfiles, alterar a configuração do Reflex ou alegar que instalação/build/navegador foram validados para esse ajuste.

## Decisions

- Manter os intervalos `^` já presentes no manifesto: eles permitem atualizações dentro do intervalo compatível de cada versão, sem adicionar/remover pacotes.
- Manter os lockfiles existentes sem regeneração. O `package-lock.json` atual registra os mesmos constraints de raiz; a resolução efetiva das versões continua sob controle do lockfile.
- Usar constraints exatos como rollback se uma instalação futura revelar incompatibilidade; qualquer regeneração de lockfile deverá ser registrada e validada em uma change apropriada.

## Risks / Trade-offs

- [Uma atualização futura do lockfile pode selecionar versões compatíveis diferentes e alterar a UI ou o build] → validar a atualização em instalação isolada e conservar o lockfile aprovado.
- [A alteração local pode não ter sido acompanhada por instalação limpa] → manter a tarefa de instalação limpa pendente; esta publicação comprova somente sintaxe JSON e correspondência dos constraints de raiz.
