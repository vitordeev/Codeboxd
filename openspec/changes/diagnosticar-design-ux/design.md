## Context

App Reflex 0.9 com Tailwind v4 e Radix Themes. O estilo vem de três fontes que se sobrepõem: `assets/codeboxd.css` (632 linhas, base), `assets/codeboxd-visual.css` (661 linhas, camada de tokens `--cb-*` que sobrescreve a base) e classes Tailwind/CSS inline nas páginas Python (`Codeboxd_main/pages/*.py`, com `CUSTOM_CSS` em `login.py`). O site publicado roda no Netlify (frontend) e Render (backend), com limite de requisições.

## Goals / Non-Goals

**Goals:**
- Diagnosticar hierarquia, tipografia, cor/contraste, espaçamento, cards, botões e estados, formulários, navegação, overflow em 390 px, imagens, acessibilidade e microtextos.
- Medir o que der para medir e registrar o método.
- Propor tokens e um plano em etapas pequenas para aprovação.

**Non-Goals:**
- Alterar código, CSS ou componentes.
- Fazer login, usar contas de teste ou capturar telas privadas.
- Rodar a suíte de testes (pouca memória) ou Docker.

## Decisions

- **Capturas só como visitante**: Playwright em Python (`.venv`), Chrome headless, 1440 e 390 px, no máximo ~40 carregamentos com 4 s ou mais entre eles, para respeitar o limite do backend. Alternativa descartada: capturar com conta de teste, porque o pedido proíbe login.
- **Capturas fora do Git**: salvas na pasta temporária da sessão (`design-capturas/`); o relatório cita só o nome do arquivo.
- **Métricas no navegador**: um script no próprio Playwright mede overflow horizontal, alvos de toque abaixo de 44 px, imagens sem `alt`, campos sem rótulo e botões sem nome acessível.
- **Inventário de CSS por script**: contagem de valores distintos de `font-size`, `border-radius`, espaçamentos e cores hex nos dois arquivos CSS.
- **Contraste**: fórmula de luminância relativa da WCAG 2.x, calculada em Python para os pares principais tirados do CSS.

## Risks / Trade-offs

- [Telas privadas não capturadas] → avaliadas pelo código; o relatório marca a diferença entre "visto no navegador" e "lido no código".
- [Dados dinâmicos (capas, membros) mudam entre visitas] → o relatório descreve padrões, não itens específicos.
- [Fundos com gradiente e transparência] → contraste calculado com a cor sólida mais próxima; marcado como aproximado.
- [Limite de requisições do backend] → pausas de 4 s e teto de carregamentos.
