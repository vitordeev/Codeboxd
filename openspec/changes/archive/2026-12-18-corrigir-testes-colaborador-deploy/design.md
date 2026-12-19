## Context

Evidências de 18/12/2026, no site publicado e com conta de teste:
- O seletor do perfil aceitou as imagens, mas "Salvar perfil" não enviou nada sem antes "Preparar".
- Com "Preparar", `POST /_upload` no Render respondeu 200, e o Cloudinary recusou o envio ao salvar.
- O ping da API do Cloudinary com as credenciais locais respondeu 200.
- TMDB devolve "Avengers: Doomsday" (título em pt-BR "Vingadores: Doutor Destino") com popularidade de cerca de 1600; os demais "Doomsday" têm menos de 11.

## Decisions

- **Elegibilidade:** remover as consultas de `user_follow` e o campo `mutual`, e tirar a pré-condição `mutual` dos dois POST. O motivo `not_mutual` continua mapeado no app para respostas antigas.
- **Perfil:** usar o mesmo padrão já usado pela foto do post (`image_picker(id, handler)`, preparação no `on_drop`), sem criar um componente novo. Os handlers `stage_profile_avatar` e `stage_profile_banner` não mudam.
- **Diagnóstico:** um `logger.warning` com status e mensagem do Cloudinary, cortando "String to sign". A mensagem para o usuário continua genérica.
- **Relevância:** `relevance = title_score + log10(1 + popularidade)`. A popularidade vem de um campo `popularity` no item do catálogo, que não entra nos payloads do Xano (eles listam as chaves explicitamente).
  - Pesos escolhidos com resultados reais: "Doomsday", "Duna", "Batman", "Naruto", "Homem-Aranha" e "Harry Potter".
  - Livros usam edições × 2, porque × 5 punha livros de Batman acima dos filmes.
- Franquia e universo não são consultados (exigiriam chamadas extras por resultado). A popularidade e o título original cobrem o caso relatado, e o ano continua visível no card para diferenciar obras de mesmo nome.

## Risks / Trade-offs

- [Conversa com desconhecidos] → bloqueio, denúncia, limite de 20 envios por minuto e conta desativada continuam valendo.
- [Popularidade de fontes diferentes não é comparável] → escala log e pesos calibrados, e o casamento exato com o título continua pesando mais quando a popularidade é parecida.
