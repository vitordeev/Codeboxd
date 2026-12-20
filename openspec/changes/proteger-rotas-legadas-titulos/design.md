## Decisões

- **Checagem explícita em vez de consertar `enforce_role`.** O padrão já está publicado e testado em `message/send_welcome_email` (membro 403, sem login 401). Consertar a função do Quick Start mudaria comportamento em pontos não revisados.
- **Proteger as rotas em vez de apagá-las.** Apagar não se desfaz com segurança pela publicação parcial. Proteger basta e pode ser revertido a partir do backup.
- **Testar sem gravar.** O teste do membro chama DELETE e PATCH num id inexistente (999999999). A checagem vem antes de qualquer gravação, então um 403 prova a proteção sem tocar nos dados. Como controle, a quantidade de linhas da tabela é lida antes e depois.

## Riscos

- O documento remoto pode estar diferente do repositório. O script de publicação compara o remoto com o repositório antes de aplicar e para se algo além dos 4 documentos for mudar.
