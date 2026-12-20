## Decisions

- **Busca:**
  - o campo usa `default_value=S.search_term` e `key=S.search_term`;
  - o termo só muda no envio ou quando o app altera o valor (por exemplo, ao trocar de categoria), e nesses casos o campo é recriado com o valor novo;
  - o handler `update_search_term` continua existindo, porque os testes de rascunho o usam.
- **404:**
  - `app.add_page(not_found_page, route="404")` reaproveita o `shell` do site;
  - o `404.html` exportado continua sendo a entrada do site (SPA), e o texto da 404 é montado no navegador;
  - por isso as rotas dinâmicas servidas pela Netlify com o `404.html` não mostram a 404 nem por um instante (conferido com um servidor local que imita a Netlify).
- **Denunciar:** `quiet-button report-link` (cinza `#a6a2ad`, contraste acima de 7:1 no fundo escuro). O menu "⋯" fica para a etapa de cards.
- **Selo:** a opção oficial do Reflex 0.9 (`show_built_with_reflex`) desliga o selo no build de produção.
