## 1. Preparação

- [x] 1.1 Criar a worktree `design/diagnostico-ux-20261218` a partir de `origin/main` (`e878825`) e a change com `skip_specs: true`. Evidência: `git worktree add` concluído; `.openspec.yaml`.
- [x] 1.2 Ler AGENTS.md, `openspec/README.md`, a skill `frontend-design` e o plano esboçado (`plan-for-review.md`, usado como ponto de partida).

## 2. Coleta (somente leitura)

- [x] 2.1 Capturar como visitante, sem login, as páginas públicas em 1440 e 390 px: início, busca, ficha, listas, comunidade, perfil público, login, cadastro, recuperação, termos, privacidade, 404, feed e biblioteca como visitante. Evidência: 39 capturas em `scratchpad/design-capturas/` (fora do Git); 31 carregamentos, com pausa de 4 s ou mais.
- [x] 2.2 Medir no navegador overflow, alvos de toque, `alt`, rótulos, nomes acessíveis, fontes aplicadas e combinações de tamanho e peso. Evidência: `metricas.json` e `metricas2.json` (fora do Git), resumidos na seção "Medidas objetivas" do diagnóstico.
- [x] 2.3 Inventariar o CSS (tamanhos de fonte, raios, espaçamentos, cores). Evidência: script `inventario_css.py` (scratchpad): 34 tamanhos, 24 raios, 53 espaçamentos, 243 cores hex.
- [x] 2.4 Calcular o contraste WCAG dos pares principais. Evidência: `contraste.py` (scratchpad); tabela no diagnóstico.
- [x] 2.5 Avaliar pelo código as telas que exigem login (feed de membro, editor de perfil, mensagens, admin). Evidência: seções 2.7 a 2.9 e 2.13 do diagnóstico, com arquivo:linha.

## 3. Entregáveis

- [x] 3.1 Escrever `validation/diagnostico-2026-12-18.md`: resumo dos 10 problemas, diagnóstico por tela, direção visual em tokens e plano em etapas.
- [x] 3.2 Validar a change. Evidência: `openspec validate diagnosticar-design-ux --type change` (resultado registrado abaixo).
- [x] 3.3 Conferir que o diff não contém segredos ou dados pessoais (padrão de varredura de segredos do pedido) e fazer um commit local, sem push.

### Registro de validação

- `openspec validate diagnosticar-design-ux --type change`: aprovado em 18/12/2026.
- Varredura do diff com o padrão acima: nenhuma ocorrência.
- Sem testes automatizados (pouca RAM), sem Docker, sem login e sem alteração de código do app.

### Limitações

- Telas com login não foram vistas renderizadas; a perda de letras na busca foi reproduzida só com digitação automatizada (falta confirmar à mão num celular real). Detalhes na seção "Limitações" do diagnóstico.

## 4. Próximas changes (aguardam aprovação)

- [ ] R0 `corrigir-ux-urgente-publico`: busca sem perda de letras, 404 própria, "Denunciar" fora do botão principal e oculto para visitantes, textos das mensagens, acentos, selo do Reflex.
- [ ] R1 `criar-tokens-design`: tokens, fonte Archivo hospedada, um só amarelo, limpeza de CSS morto.
- [ ] R2 `unificar-componentes-base`: botões, campos, checkbox, avisos, esqueleto, estado vazio, menu "⋯", alvos de 44 px, página `/design` (admin).
- [ ] R3 `redesenhar-cards-obra`: card de obra único, placeholders por tipo, ficha da obra.
- [ ] R4 `redesenhar-acesso`: login, cadastro e recuperação num layout só.
- [ ] R5 `redesenhar-social`: perfil, comunidade, listas e feed (avaliar dados do Xano para o mosaico de capas).
- [ ] R6 `navegacao-mobile`: menu por tipo de visitante, barra inferior, Início com abas.
- [ ] R7 `alinhar-mensagens-admin`: tokens e alvos em mensagens e admin.
- [ ] R8 `auditar-acessibilidade`: nova medição completa de acessibilidade.
