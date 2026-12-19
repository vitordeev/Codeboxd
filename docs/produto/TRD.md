# TRD — Documento de requisitos técnicos

Atualizado em 18/12/2026, a partir do `main` em `26ccb41`.

## 1. Visão geral da arquitetura

O Codeboxd é um app [Reflex](https://reflex.dev) (Python). O Reflex gera um frontend React estático e um backend Python que guarda o estado de cada sessão e conversa com o navegador por WebSocket. O banco de dados e as regras de negócio ficam no Xano.

```mermaid
flowchart LR
    U[Navegador] -->|HTML/JS estático| N[Netlify<br/>codeboxds.netlify.app]
    U <-->|WebSocket /_event| R[Render<br/>backend Reflex, 1 processo]
    R -->|HTTPS + token do usuário| X[(Xano<br/>auth + API Codeboxd)]
    R -->|upload assinado| C[Cloudinary<br/>imagens]
    U -->|carrega imagens| C
    R --> T[TMDB<br/>filmes e séries]
    R --> K[Kitsu<br/>animes]
    R --> O[Open Library<br/>livros]
    R --> D[DeepL<br/>tradução]
    X --> S[SendGrid<br/>e-mail de recuperação]
```

| Peça | Papel | Onde está configurada |
| --- | --- | --- |
| Netlify | Serve o frontend estático gerado por `reflex export`. Reescreve qualquer rota para `/404.html` (fallback SPA) e aplica headers de segurança. | `netlify.toml`, `tools/netlify_build.py` |
| Render | Roda só o backend: `reflex run --env prod --backend-only`, plano gratuito, health check `/ping`, deploy automático a cada push no `main`. | `render.yaml`, `docs/DEPLOY_RENDER.md` |
| Xano | Banco (18 tabelas) e endpoints. Dois grupos usados pelo app: Authentication (`XANO_AUTH_URL`) e Codeboxd (`XANO_SOCIAL_URL`). | `xano/` (cópia versionada dos contratos) |
| Cloudinary | Hospeda foto de perfil, banner, capas manuais, imagens de publicações e fotos de mensagens. | `services/cloudinary_uploads.py` |
| TMDB, Kitsu, Open Library | Catálogo externo; Jikan aparece como fonte reconhecida de identificadores de anime em dados antigos e no admin. | `services/catalog.py` |
| DeepL | Tradução de descrições de animes e livros para PT-BR, no servidor. | `services/translation.py` |
| SendGrid | Envio do código de recuperação de senha, chamado pelo Xano. | `xano/api/authentication/reset/request_reset_link_GET.xs` |

Observações importantes:

- O plano gratuito do Render hiberna sem tráfego; a primeira visita depois disso demora mais.
- Sem Redis, o Reflex roda com **um único processo** no Render. Isso permite um limitador de ritmo em memória que enxerga todo o tráfego para o Xano (ver seção 4).

## 2. Fluxo de uma requisição

1. O navegador baixa o frontend da Netlify e abre um WebSocket com o backend no Render (`REFLEX_API_URL` é embutido no build da Netlify).
2. Cada clique dispara um evento Reflex. O backend executa o handler do estado (`Codeboxd_main/state/*.py`).
3. O handler chama o Xano por `services/api.py` (`request()`), sempre com o token do usuário no cabeçalho `Authorization`. O cliente HTTP não guarda cookies e a identidade é sempre da requisição, nunca da conexão.
4. Antes de cada chamada, o limitador reserva uma vaga na janela de 20 s. Leituras (GET) que recebem 429 com espera curta (até 3 s) são repetidas até 3 vezes; gravações nunca são repetidas automaticamente.
5. O Xano valida a sessão (`Security/require_current_session`), aplica as regras (dono, participante, admin, bloqueio) e responde.
6. O backend atualiza o estado; o Reflex envia só as diferenças ao navegador.

Uploads de imagem: o navegador envia o arquivo ao backend; o backend confere tipo real (assinatura do arquivo), tamanho (até 5 MB) e envia ao Cloudinary com assinatura feita no servidor; o Xano grava apenas a URL HTTPS e só aceita URLs do Cloudinary no caminho do próprio usuário (`codeboxd/avatars/u{id}`, `banners`, `posts`, `messages`, `manual-covers`).

## 3. Autenticação e sessão

- **Cadastro** (`POST /auth/signup`): exige `terms_accepted=true` e grava `terms_version` e `terms_accepted_at`; cria `user`, `profile` e as listas padrão.
- **Login** (`POST /auth/login`): devolve um token do Xano com validade de 24 h e `extras = {session_version, purpose: "session"}`. Após 5 falhas seguidas, a conta fica 15 min sem login (`login_failed_attempts`, `login_locked_until`); o evento é registrado.
- **Onde o token fica:** com "lembrar de mim", no cookie `codeboxd_auth` (24 h, `SameSite=Lax`, `Secure` quando `COOKIE_SECURE=true`); sem isso, no `sessionStorage` (some ao fechar a aba).
- **Validação:** o backend chama `GET /auth/me`. Para navegação comum de membro, a identidade confirmada é reaproveitada por 60 s; gravações e telas de admin sempre revalidam. Um 401/403 limpa a sessão; um 429 ou queda do provedor não desloga.
- **Revogação:** todo endpoint autenticado confere `session_version`. Trocar a senha incrementa esse número e invalida os tokens antigos. Conta desativada (`account_status = disabled`) é recusada em toda chamada.
- **Recuperação de senha:** `GET /reset/request-reset-link` gera um código de 6 dígitos (guardado com hash, 15 min, até 5 tentativas) e envia pelo SendGrid; `POST /reset/magic-link-login` troca o código por uma credencial de 5 min com `purpose: "password_reset"`; `POST /reset/update_password` grava a nova senha, que precisa ser diferente da atual.
- **CORS:** com `REFLEX_DEPLOY_URL` definido, o backend aceita só a origem do frontend publicado e as de `localhost` (`rxconfig.py`).
- **Admin:** os endpoints `admin/*` exigem `role == "admin"` e conta ativa.

## 4. Limites e caches

| Mecanismo | Valor | Onde |
| --- | --- | --- |
| Limite do plano do Xano | ~10 pedidos por 20 s; o 11º recebe 429 com `Retry-After: 20` | Medido em 18/12/2026 |
| Limitador do backend | `XANO_RATE_LIMIT_PER_20S` (padrão 10; `0` desliga). Espera a vaga por até 15 s; se passar disso, falha na hora com "Muitas solicitações" sem chamar o Xano | `services/api.py` |
| Prazo por chamada ao Xano | 20 s no total, conexão 3 s, leitura 10 s | `services/api.py` |
| Cache de navegação (por sessão) | Leituras comuns 15 s; referências (`/media` sem busca, `/profiles`) 60 s; última cópia usada em caso de 429 por até 5 min; qualquer gravação invalida | `state/social.py` |
| Cache de catálogo (processo) | Respostas públicas dos provedores 5 min; resultados montados até 256 entradas | `services/catalog.py` |
| Prazo por provedor de catálogo | 12 s | `services/catalog.py` |
| Imagens | PNG, JPG, WEBP ou GIF, até 5 MB, uma por publicação ou mensagem | `services/cloudinary_uploads.py` |

## 5. Variáveis de ambiente (só nomes)

Valores reais ficam no painel do Render (`sync: false`), na Netlify ou no `.env` local, que nunca é versionado.

| Variável | Onde | Para quê |
| --- | --- | --- |
| `REFLEX_SECRET_KEY` | Render (gerada) | Chave das sessões do Reflex, estável entre deploys |
| `REFLEX_DEPLOY_URL` | Render | Origem do frontend; restringe o CORS |
| `REFLEX_API_URL` | Netlify (build) | Endereço do backend embutido no frontend |
| `PYTHON_VERSION` | Render, Netlify | Versão do Python |
| `COOKIE_SECURE` | Render | Cookie de login só por HTTPS |
| `XANO_AUTH_URL`, `XANO_SOCIAL_URL` | Render | Grupos Authentication e Codeboxd do Xano |
| `XANO_BASE_URL` | Render | Grupo legado "Titulos"; o app atual não o usa (ver divergências) |
| `XANO_RATE_LIMIT_PER_20S` | Render | Limitador de ritmo |
| `TMDB_READ_TOKEN` | Render | Catálogo de filmes e séries |
| `DEEPL_API_KEY` | Render | Tradução |
| `SENDGRID_API_KEY`, `SENDGRID_FROM` | Xano (e declaradas no Render) | E-mail de recuperação |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Render | Upload assinado |
| `CLOUDINARY_UPLOADS_ENABLED` | Render e Xano | Liga imagens de publicações |
| `CLOUDINARY_POST_IMAGES_CONTRACT_READY` | Xano | Segunda trava das imagens de publicações |
| `CLOUDINARY_PROFILE_IMAGES_ENABLED` | Render | Liga foto e banner no Cloudinary |
| `CLOUDINARY_MANUAL_COVERS_ENABLED` | Render | Liga capas manuais no Cloudinary |
| `LIBRARY_PAGINATION_ENABLED` | Render | Paginação da biblioteca no Xano |
| `DEFAULT_LIST_IDENTITY_ENABLED` | Render | Identidade fixa das listas padrão (`default_key`) |

## 6. Deploy

1. **Backend:** push no `main` → Render instala `requirements.txt` e inicia o backend. Detalhes em `docs/DEPLOY_RENDER.md`.
2. **Frontend:** Netlify roda `pip install -r requirements.txt && python tools/netlify_build.py` e publica `.web/build/client`. Detalhes em `docs/DEPLOY_NETLIFY.md`.
3. **Xano:** os arquivos em `xano/` são a cópia versionada; publicar no Xano é um passo separado, feito com backup, prévia e conferência de leitura depois.
4. Ordem da primeira publicação: Render → URL do backend → Netlify com `REFLEX_API_URL` → `REFLEX_DEPLOY_URL` no Render.

Headers na Netlify: `X-Content-Type-Options`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Strict-Transport-Security`, `Permissions-Policy` (câmera liberada só para o próprio site) e CSP em modo relatório (não bloqueia).

## 7. Testes

- Framework: `unittest` da biblioteca padrão. Comando completo: `python -m unittest discover -s tests -q`. São cerca de 100 arquivos e mil testes.
- A máquina de desenvolvimento tem pouca memória: prefira rodar só os arquivos afetados, por exemplo `python -m unittest tests.test_private_messages_state -q`.
- `playwright` (em `requirements-dev.txt`) é usado pelos roteiros de navegador em `tools/`, que exigem autorização e contas de teste.
- Compilação: `reflex compile --dry`.
- Sem Docker, por decisão do usuário.

## 8. OpenSpec

Todo trabalho que altera arquivos precisa de uma change ativa em `openspec/changes/` com proposta, design e tarefas. As specs vigentes ficam em `openspec/specs/` (37 capacidades). Ao concluir, a change é validada, sincroniza seus deltas nas specs e é arquivada em `openspec/changes/archive/AAAA-MM-DD-nome/`. Detalhes em [REGRAS_IA.md](REGRAS_IA.md).

## 9. Decisões técnicas relevantes

| Decisão | Motivo | Registro |
| --- | --- | --- |
| Frontend na Netlify, backend no Render | Netlify não roda o backend Python com WebSocket | `2026-12-18-hospedar-backend-render`, `2026-12-18-preparar-deploy-netlify` |
| Um processo no Render + limitador em memória | O plano do Xano recusa acima de ~10 pedidos/20 s | `2026-12-18-reduzir-429-xano-producao` |
| Imagens no Cloudinary, só a URL no Xano | O armazenamento do Xano marcava as imagens e não guardava o banner | `2026-12-17-hospedar-avatar-e-capas-manuais-cloudinary`, `2026-12-17-persistir-banner-perfil-cloudinary` |
| Fila de limpeza de imagens antigas (`post_image_asset`) | Nunca apagar no Cloudinary sem registro e reivindicação | `registrar-pacote-publicacao-xano-cloudinary` (ativa) |
| Mensagens entre quaisquer membros ativos | Pedido do usuário após o teste do colaborador | `corrigir-testes-colaborador-deploy` (arquivada em 18/12) |
| Sem tempo real nas mensagens | Manter o escopo do primeiro ciclo | `2026-12-18-implementar-mensagens-privadas` |
| Bloqueio com motivo genérico | Não revelar a quem foi bloqueado | `2026-12-18-bloquear-membros-menu-perfil` |
| Câmera ou galeria em todos os uploads | Facilitar o uso no celular | `2026-12-18-trocar-upload-por-camera-galeria` |
| Aceite de termos versionado e limite de login | Base legal e proteção contra força bruta | `2026-12-18-proteger-cadastro-login-cors` |
| Execução local com `.venv`, sem Docker | Decisão do usuário | `AGENTS.md` |

## 10. Divergências encontradas

- `services/xano_client.py` é código antigo sem uso: nada o importa e ele falharia na importação sem `XANO_BASE_URL`. `XANO_BASE_URL` só existe por causa dele e do grupo `titulos`, que o app não chama.
- `CLOUDINARY_POST_IMAGES_CONTRACT_READY` é lida só pelo Xano, mas está declarada no `render.yaml`.
- O `.env.example` não lista `REFLEX_DEPLOY_URL` nem `REFLEX_API_URL`.

---
Fontes: `render.yaml`, `netlify.toml`, `rxconfig.py`, `.env.example`, `requirements-dev.txt`, `Codeboxd_main/services/api.py`, `services/xano_client.py`, `services/catalog.py`, `services/cloudinary_uploads.py`, `state/session.py`, `state/social.py`, `tools/netlify_build.py`, `xano/api/authentication/**`, `xano/function/security/require_current_session.xs`, `docs/DEPLOY_RENDER.md`, `docs/ADMIN_OPERATIONS.md`, `openspec/changes/archive/2026-12-18-reduzir-429-xano-producao/design.md` e demais changes citadas.
