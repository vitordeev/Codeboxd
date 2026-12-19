## ADDED Requirements

### Requirement: Relevância com popularidade na busca
O sistema SHALL ordenar os resultados da busca combinando o casamento com o título (exato, frase ou todas as palavras, inclusive no título original) com a popularidade informada pela fonte, e SHALL manter fora os resultados cujo título não contém os termos pesquisados.

#### Scenario: Obra conhecida com nome parcial
- **WHEN** o membro pesquisa "Doomsday"
- **THEN** "Avengers: Doomsday" aparece antes de obras obscuras chamadas exatamente "Doomsday", e essas continuam na lista

#### Scenario: Popularidade parecida
- **WHEN** duas obras têm popularidade parecida e só uma tem o título exato
- **THEN** a de título exato aparece primeiro
