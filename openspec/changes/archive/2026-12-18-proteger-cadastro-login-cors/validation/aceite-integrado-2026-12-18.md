# Aceite integrado — 18/12/2026

Ambiente: app local em modo produção (`reflex run --env prod --single-port`, porta 3030) a partir da junção local de `main` com `feat/camera-galeria-20261218` e `sec/documentos-legais-headers-20261218`; Xano e Cloudinary reais; Chrome headless via Playwright em 1440×900 e 390×844. Capturas ficaram fora do repositório.

Contas descartáveis criadas para o teste, com e-mail `@example.com` (domínio reservado, nenhum envio): A (62), B (63), C (64), mais 65 e 66 criadas pela tela de cadastro. Destino dos dados: mantidas como contas de teste identificadas pelo prefixo `cbteste`; as fotos de teste ficam em `codeboxd/messages/u62/`. Nenhum dado de membros reais foi alterado.

## API (contas A, B, C)
- Seguir mútuo A↔B; C segue A sem ser seguido de volta.
- A abre conversa com B: OK. C abre conversa com A: 403. C lê o histórico de A-B: 403.
- A envia texto; reenvio com a mesma chave devolve a mesma mensagem (sem duplicar). B responde.
- A sobe foto ao Cloudinary (pasta `codeboxd/messages/u62/`) e envia mensagem só com foto; B vê a foto no histórico; a prévia na caixa de B é "📷 Foto".
- B denuncia uma mensagem de A: 200. Recebimento na fila do admin não conferido (sessão de admin de teste expirada).
- A bloqueia B: `GET /blocks` → `[63]`; B seguir A, B enviar e A enviar: 403; a conversa some da caixa de A e continua na de B.
- A desbloqueia B (depois de um 429 do limite de requisições do Xano, repetido com pausa): `blocked_ids` vazio; os dois voltam a se seguir; A envia; a conversa volta à caixa de A.

## Cadastro e login (proteger-cadastro-login-cors)
- Publicação no Xano com backup e prévia: tabela `user` (4 campos novos; demais diferenças só padrões `=0` omitidos na exportação), `auth/signup` e `auth/login`; 0 outros documentos alterados.
- Cadastro sem `terms_accepted` → 400; com `terms_accepted=false` → 400; com aceite → conta criada com `terms_version = 2026-12-18` e `terms_accepted_at` gravados.
- Login: e-mail inexistente → 403; 5 senhas erradas na conta C → `login_locked_until` gravado exatamente 900 s depois da quinta falha; senha certa durante o bloqueio → 403; depois do prazo, login OK. Outra conta não é afetada.
- Navegador: em 1440 e 390 o checkbox aparece desmarcado, com links para `/termos` e `/privacidade`; o formulário é inválido sem aceite; sem overflow. Dois cadastros feitos pela tela (contas 65 e 66) gravaram versão e data do aceite.

## Bloqueio pelo menu da foto (navegador)
- 1440, conta A no perfil de B: passar o mouse na foto abre o menu (Ver perfil, Deixar de seguir/Seguir, Mensagem, Bloquear); Bloquear → confirmação → aviso "Você bloqueou este membro"; Desbloquear → confirmação → aviso some. Sem erros de página.
- 390: o toque na foto abre o menu com os mesmos itens; sem overflow.
- Primeira tentativa esbarrou no limite de requisições do Xano (429): o app mostrou "Muitas solicitações. Tente novamente em 20 segundos." Achado menor: o diálogo de confirmação com erro continuou aberto ao navegar para Mensagens (registrado em `verificacoes-pos-lancamento`).

## Fotos nas mensagens (navegador)
- 1440 e 390: conversa com balões dos dois lados, fotos do histórico exibidas, botões "Tirar foto" e "Escolher da galeria" no compositor, sem overflow.
- 1440: anexar PNG pela galeria mostra o nome do arquivo; enviar com legenda "Foto pelo navegador" exibe a nova foto no balão.
- Sem o `.env` corrigido (cópia antiga com a linha 13 malformada), os botões não aparecem porque a flag de uploads não é lida — comportamento esperado da flag.

## Câmera e galeria nas outras telas
- Editor de perfil (1440): "Tirar foto" e "Galeria" para banner e foto de perfil, com "Preparar banner"/"Preparar foto".
- Rodapé com "Termos de Uso" e "Privacidade".
- Não conferidos em navegador por falta de memória da máquina (o sistema encerrou o app duas vezes): seletor da imagem do post no diálogo "Criar publicação", capas do admin e as telas em 390; câmera real só em celular.
