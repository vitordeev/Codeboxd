# Design

## Context

Consulte `proposal.md` para motivação e escopo. `assets/codeboxd.css` já concentra estilos globais e responsivos, usa Inter e define `--yellow: #f5c810`; o login também declara estilos próprios e uma tonalidade amarela legada. `Codeboxd_main/pages/login.py` registra o CSS global e `assets/catalog-rail-drag.js` no cabeçalho compartilhado. A change anterior de UI/UX foi cancelada e revertida; seus artefatos e tarefas são somente históricos.

As telas sociais e administrativas são áreas de encontro com o trabalho de imagens. A aparência pode evoluir, mas os helpers, a origem das URLs, o fallback e a lógica de imagem precisam continuar intactos. Execução e validação serão locais com `.venv`, sem Docker e sem operações remotas em Xano.

## Goals / Non-Goals

**Goals:**

- Fazer uma camada visual progressiva que possa ser revisada por grupo de telas e revertida sem reorganizar os módulos existentes.
- Preservar navegação, semântica, responsividade, foco visível, movimento reduzido e dimensões/áreas de interação dos controles.
- Usar as referências visuais disponíveis no projeto durante a revisão, mantendo a identidade atual como base.

**Non-Goals:**

- Reescrever componentes ou extrair a lógica de negócio das páginas.
- Criar ou alterar qualquer comportamento, contrato, dado, rota, estado, integração, imagem ou regra de fallback.
- Refatorar a lógica do carrossel, seus seletores estruturais, eventos ou `assets/catalog-rail-drag.js`.

## Decisions

1. **Adicionar uma folha visual separada, carregada após os estilos globais.** Manter `assets/codeboxd.css` e os estilos existentes como base; a nova `assets/codeboxd-visual.css` conterá os tokens e ajustes deste trabalho. Carregá-la no cabeçalho compartilhado depois da folha atual e dos estilos inline do login, sem remover nem reordenar a inclusão do script de arraste. Isso reduz conflitos e permite desligar a camada visual; editar diretamente toda a folha global ou duplicar regras dentro de cada tela seria mais difícil de revisar.

2. **Reutilizar os seletores e a estrutura existentes sempre que possível.** Aplicar primeiro CSS às classes atuais. Alterações de marcação ficam limitadas a classes de apresentação necessárias e em pequenos trechos. Não criar componente de imagem nem mover helpers de `social.py`/`admin.py`: um componente novo poderia perder, alterar ou duplicar a origem da URL e o fallback.

3. **Trabalhar em três lotes com aceite independente.** Primeiro Home/catálogo; depois feed, perfil e listas; por fim conta e administração. Cada lote recebe revisão desktop/celular antes do próximo. Se um requisito visual implicar comportamento novo, alteração de imagens ou contrato, interromper esse item e propor change/decisão separada em vez de ampliar esta.

4. **Preservar o carrossel como contrato de interação.** Não alterar `assets/catalog-rail-drag.js` nem substituir os contêineres ou seletores dos trilhos. A nova camada não deve remover `overflow-x`, mudar o fluxo de rolagem, interceptar ponteiro/clique ou impedir scroll vertical/toque. Conferir clique, arraste, trackpad/toque, teclado, carregamento incremental e trilho sem overflow conforme o roteiro manual registrado pelo usuário.

5. **Tratar a stylesheet atual como referência de tokens.** A variável global `--yellow: #f5c810` é a fonte de verdade visual; alinhar declarações legadas do login apenas se necessário para consistência, sem introduzir uma paleta concorrente. Inter permanece a fonte tipográfica existente. Cores de estado, contraste e foco devem ser explícitos, sem comunicar sucesso/erro apenas pela cor.

6. **Validar visual e funcionalmente, sem inferir aceite por compilação.** Para cada lote, executar verificações locais relevantes e testar no navegador 1440px e 390px. Verificar imagens presentes, ausentes e quebradas em cenários controlados; a validação não altera dados reais nem chama endpoints de escrita. Registrar separadamente testes locais e aceite manual, incluindo limitações de acesso ao navegador.

## Risks / Trade-offs

- **Regras novas podem competir com estilos inline ou Reflex/Tailwind** → carregar a camada visual no fim do cabeçalho, usar seletores específicos apenas quando necessário e conferir cada tela no navegador.
- **Mudanças de CSS podem afetar indiretamente fallback ou trilhos** → preservar marcação e classes estruturais, não tocar helpers/scripts, e executar os cenários visuais e de arraste antes de concluir cada lote.
- **O escopo por telas pode revelar diferenças não cobertas por classes compartilhadas** → limitar a mudança à apresentação, registrar o seletor/tela afetado e separar qualquer necessidade comportamental em outra change.
- **Aceite completo exige validação manual** → manter tarefas do navegador abertas até evidência real; compilação e testes simulados não substituem o roteiro manual.

## Migration Plan

Não há migração de dados, dependências ou publicação Xano. Aplicar localmente os três lotes em ordem, com compilação e verificações pertinentes após as alterações. A reversão consiste em remover a inclusão da folha visual e seus estilos/classes associados, mantendo intactos os arquivos e funcionalidades anteriores. Não fazer commit, push, merge, rebase ou deploy sem autorização explícita.
