## 1. Relatório de passagem

- [x] 1.1 Criar o relatório com as seis seções, o histórico e as decisões para o próximo prompt.
- [x] 1.2 Conferir referências, conteúdo sensível e validação OpenSpec.
- [x] 1.3 Registrar as decisões de 02/12, o roteiro manual e a prévia do lote documental.
- [x] 1.4 Registrar a triagem das tarefas abertas e o resultado da regressão local do catálogo manual.
- [x] 1.5 Registrar a pausa do banner e das demais mudanças de imagens.
- [x] 1.6 Conferir e registrar os commits de 02/12 nas branches locais e remotas.
- [x] 1.7 Auditar duplicatas, inventário, pacotes e conteúdo potencialmente sensível antes de publicar.
- [x] 1.8 Registrar a preparação do núcleo em branch isolada e a exclusão local do relatório.
- [x] 1.9 Registrar a proposta de sanitização, a rechecagem do índice e os diffstats simulados.

Em 02/12, `git check-ignore -v` retornou 1 para o relatório. Um índice isolado produziu o diffstat de 156 arquivos documentais contra o HEAD local antes de anexar a listagem. O relatório registra os arquivos de código e as evidências excluídos. O aceite do banner continua aberto na change de origem. A criação da branch e do commit depende do “ok” do usuário.

Evidência local de 01/12/2026: a change passou em `openspec validate atualizar-relatorio-agente --type change`. A verificação PowerShell confirmou as seis seções e o histórico na ordem pedida, os links relativos existentes e a ausência dos padrões de cabeçalhos de autenticação, atribuições de credenciais e URLs com query string.

Em 03/12, comparação SHA-256 de oito pares, inventário CLI, dois diffstats com índice temporário e triagem textual por caminhos registrados no relatório. A simulação não modificou o índice real nem os documentos examinados.

Preparação de 03/12: base e HEAD da branch documental em 9e70513, 28 arquivos e 360 inserções no índice isolado, diff check aprovado, OpenSpec 15/15, regra local confirmada e relatório ausente do status normal. A aprovação do commit permanece pendente.

Em 03/12, a triagem de 28 blobs preparados não encontrou correspondências. Os 10 caminhos retidos foram diagnosticados por linha, nove com propostas redigidas. Os diffstats de 45 e 54 arquivos foram calculados em índice temporário, sem aplicar as propostas.
