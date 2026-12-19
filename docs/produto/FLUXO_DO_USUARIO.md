# Fluxos do usuário

Atualizado em 18/12/2026. Cada fluxo tem um diagrama e um resumo em texto. As rotas são as do app publicado (`https://codeboxds.netlify.app`).

## Mapa de telas

| Rota | Tela | Quem acessa |
| --- | --- | --- |
| `/` | Início: destaques, trilhos e busca | Todos |
| `/login`, `/cadastro`, `/redefinir-senha` | Entrar, criar conta, recuperar senha | Todos |
| `/termos`, `/privacidade` | Documentos legais | Todos |
| `/obra/<id>`, `/obra` | Ficha da obra | Todos (avaliar exige conta) |
| `/perfil/<id>` | Perfil de um membro | Todos (ações exigem conta) |
| `/conta` | Meu perfil | Membro |
| `/biblioteca` | Minha biblioteca | Membro |
| `/listas` | Minhas listas e listas públicas | Membro (públicas também para visitantes) |
| `/feed` | Feed | Membro |
| `/comunidade` | Membros e sugestões | Todos (seguir exige conta) |
| `/mensagens`, `/mensagens/<id>` | Caixa de entrada e conversa | Membro |
| `/admin/login`, `/admin`, `/admin/users`, `/admin/catalog/{movies,series,books,anime}`, `/admin/reports` | Área administrativa | Admin |

## 1. Cadastro com aceite dos termos

```mermaid
flowchart TD
    A[/cadastro/] --> B[Preenche nome, usuário, e-mail, senha e confirmação]
    B --> C{Marcou o aceite dos<br/>Termos e da Política?}
    C -- Não --> E1[Mensagem: aceite os Termos de Uso e a Política]
    C -- Sim --> D{Dados válidos?<br/>usuário 3-30 a-z0-9_<br/>senha 8+ com letra e número<br/>senhas iguais}
    D -- Não --> E2[Mensagem explicando o campo]
    D -- Sim --> F[Xano cria user + profile + listas padrão<br/>grava versão e data do aceite]
    F -- E-mail ou usuário já usado --> E3[E-mail ou nome de usuário indisponível]
    F -- OK --> G[Entra automaticamente e vai para /conta]
```

O checkbox não vem marcado. O Xano também recusa cadastro sem aceite, mesmo que alguém pule a tela.

## 2. Login e bloqueio após falhas

```mermaid
flowchart TD
    A[/login/] --> B[E-mail + senha<br/>+ lembrar de mim opcional]
    B --> C{Conta travada?<br/>login_locked_until no futuro}
    C -- Sim --> X[E-mail ou senha inválidos]
    C -- Não --> D{Senha correta?}
    D -- Não --> E[Soma uma falha]
    E --> F{5 falhas seguidas?}
    F -- Sim --> G[Trava o login por 15 min<br/>registra login_locked]
    F -- Não --> X
    G --> X
    D -- Sim --> H{Conta desativada?}
    H -- Sim --> X2[Operação não permitida]
    H -- Não --> I[Zera as falhas e emite token de 24 h]
    I --> J{Papel}
    J -- admin --> K[/admin/]
    J -- membro --> L[/conta/]
```

A mensagem é sempre genérica, para não revelar se a conta existe ou está travada. Com "lembrar de mim", o login vale por 24 h mesmo fechando o navegador; sem isso, acaba ao fechar a aba.

## 3. Recuperação de senha

```mermaid
flowchart TD
    A[/redefinir-senha/] --> B[Informa o e-mail]
    B --> C{Conta ativa com<br/>esse e-mail?}
    C -- Não --> N[Não encontramos uma conta ativa]
    C -- Sim --> D[Xano gera código de 6 dígitos<br/>válido por 15 min e envia pelo SendGrid]
    D --> E[Informa código + nova senha + confirmação]
    E --> F{Código certo, no prazo<br/>e menos de 5 tentativas?}
    F -- Não --> G[Código inválido ou expirado<br/>pode pedir outro]
    F -- Sim --> H{Nova senha válida<br/>e diferente da atual?}
    H -- Não --> I[Senha não aceita<br/>pedir novo código]
    H -- Sim --> J[Senha trocada<br/>sessões antigas invalidadas]
    J --> K[Entrar com a nova senha]
```

Reenvio do mesmo e-mail só depois de 60 s.

## 4. Descoberta, busca, ficha, avaliação e listas

```mermaid
flowchart TD
    A[Início /] --> B{Como encontra a obra}
    B -- Trilhos e destaques --> F
    B -- Categoria --> F
    B -- Busca --> C[Consulta TMDB, Kitsu, Open Library<br/>e o catálogo local, inclusive obras manuais]
    C --> D[Ordena por casamento com o título<br/>+ popularidade da fonte]
    D --> F[Ficha da obra<br/>capa, descrição, trailer, onde assistir,<br/>resenhas e recomendações]
    F --> G{Tem conta?}
    G -- Não --> H[Nota guardada só no navegador<br/>recuperada depois do login]
    G -- Sim --> I[Status, nota 0-5 em meios pontos,<br/>resenha e spoiler]
    I --> J[Salva em user_media_interaction]
    F --> K[Adicionar a uma lista]
    K --> L{Lista padrão?}
    L -- Quero ver / ler --> M[Status vira Quero ver]
    L -- Já assisti / li --> N[Status vira Concluído]
    L -- Lista própria --> O[Item adicionado]
```

Abrir uma obra vinda do provedor salva a obra no catálogo local (tabela `media`) quando o membro interage com ela, para que avaliações e listas apontem sempre para o mesmo registro.

## 5. Feed e publicação com imagem

```mermaid
flowchart TD
    A[/feed/] --> B[Minhas publicações + de quem eu sigo]
    B --> C[Nova publicação]
    C --> D[Texto até 5.000, obra opcional, spoiler]
    D --> E{Imagem?}
    E -- Tirar foto ou Galeria --> F[Confere tipo e até 5 MB]
    F --> G[Reserva no Xano e envia ao Cloudinary]
    G --> H[Xano verifica a imagem e cria a publicação]
    E -- Sem imagem --> H
    H --> I[Aparece no feed]
    I --> J[Curtir / comentar / denunciar]
    I --> K[Autor: editar, trocar ou remover imagem, excluir]
    K --> L[Imagem antiga vai para a fila de limpeza]
```

Se o Cloudinary recusar o envio, a mensagem de erro aparece e o rascunho é preservado.

## 6. Perfil e edição (foto e banner)

```mermaid
flowchart TD
    A["/conta ou /perfil/id"] --> B{É o meu perfil?}
    B -- Não --> C[Ver resenhas, seguidores, seguidos<br/>menu da foto: seguir, bloquear, mensagem]
    B -- Sim --> D[Editar perfil]
    D --> E[Nome de usuário, nome de exibição, bio]
    D --> F[Foto: Tirar foto ou Galeria<br/>ou remover a atual]
    D --> G[Banner: Tirar foto ou Galeria<br/>ou remover o atual]
    E & F & G --> H[Salvar perfil]
    H --> I[Envia as imagens escolhidas ao Cloudinary]
    I --> J{Xano aceita?<br/>URL Cloudinary do próprio usuário}
    J -- Sim --> K[Diálogo fecha e o perfil atualiza]
    J -- Não --> L[Diálogo continua aberto com o erro]
```

Desde 18/12/2026 não existe mais o botão "Preparar foto": escolher a imagem já basta, e o envio acontece ao salvar. No computador, "Tirar foto" abre o seletor de arquivos.

## 7. Seguir

```mermaid
flowchart LR
    A[Menu da foto de perfil<br/>feed, comunidade, perfil, conversa] --> B{Há bloqueio<br/>entre os dois?}
    B -- Sim --> C[Seguir recusado]
    B -- Não --> D{Já segue?}
    D -- Não --> E[Seguir: user_follow criado]
    D -- Sim --> F[Deixar de seguir: registro removido]
    E --> G[Publicações da pessoa entram no meu feed]
```

O menu não aparece na própria foto nem para visitantes.

## 8. Mensagens privadas

```mermaid
flowchart TD
    A[Menu da foto: Mensagem<br/>ou /mensagens] --> B{Destinatário existe,<br/>está ativo e não há bloqueio?}
    B -- Não existe --> X1[Membro não encontrado]
    B -- Desativado ou bloqueio --> X2[Conversa indisponível<br/>motivo genérico]
    B -- Sim --> C[Abre ou recupera a conversa<br/>uma por dupla]
    C --> D[Escreve texto até 2.000<br/>e/ou anexa 1 foto até 5 MB]
    D --> E[Envio com chave de operação<br/>reenvio não duplica]
    E --> F[Mensagem salva no Xano]
    F --> G[Destinatário vê ao abrir /mensagens<br/>mesmo se estava offline]
    G --> H[Atualiza ao abrir a conversa<br/>ou pelo botão de atualizar]
```

Não é preciso seguir a pessoa. Não há notificação nem tempo real. Se o envio falhar, o rascunho fica no campo para tentar de novo. Mensagens antigas carregam em páginas de até 50.

## 9. Bloqueio

```mermaid
flowchart TD
    A[Menu da foto: Bloquear] --> B[Confirmação]
    B -- Cancela --> Z[Nada muda]
    B -- Confirma --> C[user_block criado<br/>seguir desfeito nos dois sentidos]
    C --> D[Nenhum dos dois pode seguir<br/>nem abrir conversa ou enviar mensagem]
    C --> E[Conversa some da caixa de quem bloqueou<br/>histórico preservado]
    C --> F[Perfil mostra o bloqueio<br/>com opção Desbloquear]
    F --> G[Desbloquear: remove o bloqueio<br/>seguir não volta sozinho]
```

## 10. Denúncia

```mermaid
flowchart TD
    A[Denunciar: publicação, comentário,<br/>perfil, obra, resenha ou mensagem] --> B[Motivo: spam, assédio,<br/>impróprio ou outro + descrição]
    B --> C[Xano confere o alvo e guarda<br/>uma cópia do conteúdo]
    C --> D[report com status pendente]
    D --> E[Fila em /admin/reports]
    E --> F{Decisão do admin}
    F -- Rejeitar ou resolver --> G[Status e decisão gravados<br/>event_log]
    F -->|Remover o conteúdo: só publicação,<br/>comentário, resenha ou obra| H[Publicação ou comentário excluído,<br/>resenha apagada, obra ocultada<br/>imagem vai para limpeza<br/>event_log]
```

Mensagens só podem ser denunciadas por quem participa da conversa, e ninguém denuncia a própria mensagem; a cópia guarda a mensagem e até 5 anteriores. Denúncias de perfil e de mensagem recebem decisão, mas o admin não tem ação de remoção para esses alvos (pode desativar a conta em Usuários).

## 11. Área administrativa

```mermaid
flowchart TD
    A[/admin/login/] --> B{Login ok e<br/>papel admin?}
    B -- Não --> X[Sem permissão para a área administrativa]
    B -- Sim --> C[/admin painel/]
    C --> D[Usuários: buscar, ver detalhes,<br/>desativar ou reativar com motivo]
    C --> E[Catálogo por tipo: importar de provedor,<br/>cadastrar obra manual com capa,<br/>editar, excluir se não houver uso]
    C --> F[Denúncias: analisar, decidir,<br/>remover publicação, comentário,<br/>resenha ou ocultar obra]
    D & F --> G[Registro em event_log]
```

Toda ação administrativa revalida a sessão e o papel no Xano. A rota `/admin/demo` mostra uma amostra com dados fictícios.

---
Fontes: `Codeboxd_main/Codeboxd_main.py`, `state/session.py`, `state/social.py`, `state/messages.py`, `state/admin.py`, `pages/social.py`, `pages/messages.py`, `components/image_picker.py`, `services/catalog.py`; `xano/api/authentication/**`, `xano/api/codeboxd/{profile_PUT,posts_POST,conversations_POST,conversations_conversation_id_messages_POST,blocks_user_id_PUT,follows_user_id_PUT,reports_POST,admin_*}.xs`, `xano/function/messages/eligibility.xs`; changes arquivadas `bloquear-membros-menu-perfil`, `enviar-fotos-mensagens`, `trocar-upload-por-camera-galeria`, `proteger-cadastro-login-cors`; change ativa `corrigir-testes-colaborador-deploy`.
