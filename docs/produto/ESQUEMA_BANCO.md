# Esquema do banco (Xano)

Atualizado em 18/12/2026, a partir dos arquivos `xano/table/*.xs` e `xano/api/**` do `main` (`26ccb41`). O repositório guarda a cópia versionada dos contratos; o Xano publicado deve corresponder a ela, mas só uma leitura do Xano confirma isso.

São **18 tabelas**. Todas têm `id` (chave primária) e `created_at` (padrão: agora). Um `?` depois do tipo indica campo opcional.

## Diagrama de relações

```mermaid
erDiagram
    user ||--|| profile : "tem"
    user ||--o{ user_media_interaction : "avalia"
    media ||--o{ user_media_interaction : "recebe"
    user ||--o{ user_media_list_status : "marca"
    media ||--o{ user_media_list_status : "recebe"
    user ||--o{ user_list : "cria"
    user_list ||--o{ user_list_item : "contém"
    media ||--o{ user_list_item : "aparece em"
    user ||--o{ post : "publica"
    media |o--o{ post : "citada em"
    post ||--o{ comment : "recebe"
    user ||--o{ comment : "escreve"
    post ||--o{ post_like : "recebe"
    user ||--o{ post_like : "curte"
    user ||--o{ post_image_asset : "envia"
    post |o--o{ post_image_asset : "usa"
    user ||--o{ user_follow : "segue / é seguido"
    user ||--o{ user_block : "bloqueia / é bloqueado"
    user ||--o{ conversation : "participa (low/high)"
    conversation ||--o{ private_message : "contém"
    user ||--o{ private_message : "envia"
    user ||--o{ report : "denuncia / analisa"
    user |o--o{ event_log : "gera"

    user {
        int id PK
        text name
        email email UK
        password password
        enum role
        enum account_status
        int session_version
    }
    profile {
        int id PK
        int user_id FK,UK
        text username UK
        text display_name
        text avatar_url
        text banner_url
    }
    media {
        int id PK
        text identity_key UK
        enum media_type
        text title
        bool moderation_hidden
    }
    post {
        int id PK
        int user_id FK
        int media_id FK
        text body
        text image_url
        int image_asset_record_id UK
    }
    conversation {
        int id PK
        int user_low_id FK
        int user_high_id FK
        text pair_key UK
    }
    private_message {
        int id PK
        int conversation_id FK
        int sender_id FK
        text body
        text image_url
        text identity_key UK
    }
```

`titulos` não se relaciona com nada e não é usada pelo app atual. `post_image_asset.user_id` e `post_id` são relações lógicas (o arquivo não declara `table = ...`).

## Quem pode o quê

- **Público:** sem login.
- **Membro:** qualquer usuário logado, com sessão válida (`Security/require_current_session`: conta ativa e `session_version` igual ao do token).
- **Dono:** só o autor ou titular do registro.
- **Participante:** um dos dois membros da conversa.
- **Admin:** `role = "admin"` e conta ativa.

## Tabelas

### 1. `user` — contas
| Campo | Tipo | Observação |
| --- | --- | --- |
| name | text | |
| email | email? | único, minúsculo |
| password | password? | mín. 8, com letra e número |
| role | enum? | `admin`, `member`, `moderator` (`moderator` não tem permissão própria) |
| account_status | enum? | `active`, `disabled` |
| session_version | int (0) | sobe ao trocar a senha e invalida tokens antigos |
| password_reset | object? | `token` (hash do código), `expiration`, `used` |
| password_reset_attempts / _requested_at / _format | int (0–5) / timestamp? / text? | controle do código de 6 dígitos |
| login_failed_attempts / login_locked_until | int (0–5) / timestamp? | trava de 15 min após 5 falhas |
| terms_version / terms_accepted_at | text? / timestamp? | aceite dos termos |
| username, avatar, location, updated_at | legados | o perfil público usa `profile` |

Índices: `email` único; `created_at`.
Leem: praticamente todos os endpoints autenticados (sessão e conta ativa). Gravam: `POST /auth/signup` (público, cria), `POST /auth/login` (público, contador de falhas), `GET /reset/request-reset-link` e `POST /reset/magic-link-login` (público, código), `POST /reset/update_password` (dono, com credencial de recuperação), `PUT /profile` (dono), `PUT /admin/users/{id}/status` (admin). Lista: `GET /admin/users` (admin).

### 2. `profile` — perfil público
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id | int → user | único |
| username | text | único, 3–30, minúsculo |
| display_name | text | 1–80 |
| bio | text? | até 1.000 |
| avatar_url / banner_url | text? | até 500; valor novo só se for URL Cloudinary do próprio usuário |

Leem: `GET /profiles`, `GET /profiles/{user_id}` (público); `GET /conversations`, mensagens, listas e `GET /admin/me` (membro/admin). Gravam: `POST /auth/signup` (cria), `PUT /profile` (dono).

### 3. `media` — obras do catálogo local
| Campo | Tipo | Observação |
| --- | --- | --- |
| identity_key | text | único (fonte + id externo, ou identidade interna da obra manual) |
| external_source / external_id | text? | `tmdb`, `kitsu`, `jikan`, `openlibrary`, `manual` |
| media_type | enum | `movie`, `series`, `anime`, `book` |
| title | text | 1–500 |
| description, cover_url, year, details | text?, text?, int?, json? | |
| moderation_hidden | bool (false) | obra ocultada por moderação |

Índices: `identity_key` único; `media_type`.
Leem: `GET /media`, `GET /media/{id}` (público, sem obras ocultas) e vários endpoints que conferem a obra. Gravam: `POST /media` (membro, salva obra vinda de provedor), `POST/PUT/DELETE /admin/catalog` (admin; excluir só sem interações, listas, posts ou denúncias), `POST /admin/reports/{id}/remove-target` (admin, oculta).

### 4. `user_media_interaction` — avaliação, status e resenha
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id → user, media_id → media | int | |
| identity_key | text | único por membro e obra |
| status | enum | `planned`, `in_progress`, `completed`, `dropped` |
| rating | decimal? | 0 a 5, meios pontos |
| review | text? | até 10.000 |
| spoiler | bool? | |

Leem: `GET /interactions`, `GET /library` (dono); `GET /profiles/{user_id}` (público, resenhas). Gravam: `PUT /interactions` (dono), função `Lists/set_media_list_status` (ao mexer nas listas padrão), `remove-target` (admin, resenha).

### 5. `user_media_list_status` — presença nas listas padrão
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id → user, media_id → media | int | par único |
| status | enum | `watched`, `want_to_watch` |

Leem: `GET/PUT /media-list-status/{media_id}` (dono), `GET /lists/{id}/items`, `GET /lists/public/{id}/items`. Gravam: `Lists/set_media_list_status` (via itens de lista e `PUT /media-list-status`), `DELETE /lists/{id}` (dono).

### 6. `user_list` — listas
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id → user | int | |
| default_key | text? | único; identifica as listas padrão |
| title | text | 1–120 |
| description | text? | até 2.000 |
| is_public | bool (true) | |

Leem: `GET /lists`, `GET /lists/{id}` (dono); `GET /lists/public`, `/lists/public/{id}` (público, só públicas). Gravam: `POST /lists`, `PUT/DELETE /lists/{id}` (dono), `Lists/ensure_default_list` (cadastro e criação de lista).

### 7. `user_list_item` — obras dentro das listas
| Campo | Tipo | Observação |
| --- | --- | --- |
| list_id → user_list, media_id → media | int | |
| identity_key | text | único (lista + obra) |

Leem: `GET /lists/{id}/items` (dono), `GET /lists/public/{id}/items` (público). Gravam: `POST /lists/{id}/items`, `DELETE /lists/{id}/items/{media_id}`, `DELETE /lists/{id}` (dono).

### 8. `post` — publicações
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id → user, media_id → media? | int | |
| body | text | 1–5.000 |
| spoiler | bool? | |
| image | image? | legado (armazenamento do Xano) |
| image_provider, image_public_id, image_version, image_url | text?, text?, int?, text? | imagem no Cloudinary |
| image_asset_record_id | int? | único; aponta para `post_image_asset` |
| image_revision | int (0) | evita trocas concorrentes |

Leem: `GET /posts` (público, por autor), `GET /posts/{id}/discussion` (público), `GET /feed` (membro: próprios + seguidos). Gravam: `POST /posts`, `PUT/DELETE /posts/{id}` (dono, via funções `PostImages/*`), `remove-target` (admin).

### 9. `post_image_asset` — ciclo de vida das imagens de publicações
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id, post_id? | int | relações lógicas |
| operation_key | text (32) | único por usuário |
| operation | enum | `create`, `replace` |
| state | enum | `reserved`, `verified`, `attached`, `reconciliation_required`, `cleanup_pending`, `cleanup_claimed`, `deleted` |
| cloud, public_id | text | par único |
| asset_id, version, format, bytes, width, height | vários? | metadados do Cloudinary |
| retain_until, last_error_code, attempt_count | | limpeza e tentativas |

Leem/gravam: `POST /post-image-uploads`, `GET /post-image-uploads/{id}`, `POST .../begin` (dono); funções `PostImages/create_post`, `update_post`, `queue_cleanup`; `GET /admin/post-image-cleanup-candidates`, `/admin/post-image-reconciliation-candidates`, `POST /admin/post-image-cleanup/{id}/claim` e `/result` (admin, usados pelos scripts `tools/post_image_cleanup_*`). `GET /post-image-capabilities` (público) só informa se o recurso está ligado.

### 10. `comment` — comentários
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id → user, post_id → post | int | |
| body | text | 1–2.000 |
| updated_at | timestamp | |

Leem: `GET /posts/{id}/discussion` (público). Gravam: `POST /comments` (membro), `PUT/DELETE /comments/{id}` (dono), `DELETE /posts/{id}` (dono do post, em cascata), `remove-target` (admin).

### 11. `post_like` — curtidas
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id → user, post_id → post | int | |
| identity_key | text | único (membro + post) |

Leem: `GET /likes` (dono), `GET /posts/{id}/discussion` (público). Gravam: `PUT/DELETE /posts/{id}/like` (membro), exclusão do post (dono/admin).

### 12. `user_follow` — quem segue quem
| Campo | Tipo | Observação |
| --- | --- | --- |
| follower_id → user, followed_id → user | int | par único |
| identity_key | text | único |

Leem: `GET /feed`, `GET /profiles/{user_id}` (contagens). Gravam: `PUT /follows/{user_id}` (membro; recusado se houver bloqueio), `DELETE /follows/{user_id}` (membro), `PUT /blocks/{user_id}` (desfaz nos dois sentidos).

### 13. `user_block` — bloqueios
| Campo | Tipo | Observação |
| --- | --- | --- |
| blocker_id → user, blocked_id → user | int | par único |

Leem: `GET /blocks` (dono), `GET /conversations`, `PUT /follows/{user_id}`, função `Messages/eligibility`. Gravam: `PUT/DELETE /blocks/{user_id}` (quem bloqueia).

### 14. `conversation` — conversa entre dois membros
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_low_id, user_high_id → user | int | menor e maior id; par único |
| pair_key | text | único; uma conversa por dupla |
| last_activity_at, last_message_id, last_sender_id, last_message_preview | | resumo para a caixa de entrada (prévia até 140) |

Leem: `GET /conversations` (participante; esconde as que o próprio membro bloqueou), mensagens (participante), `POST /reports` (participante). Gravam: `POST /conversations` (membro elegível cria; participante recupera), `POST /conversations/{id}/messages` (atualiza o resumo).

### 15. `private_message` — mensagens
| Campo | Tipo | Observação |
| --- | --- | --- |
| conversation_id → conversation, sender_id → user | int | |
| body | text? | até 2.000 |
| image_url, image_width, image_height | text?, int, int | foto no Cloudinary em `codeboxd/messages/u{remetente}` |
| operation_key | text | 16–64 |
| identity_key | text | único (`conversa:remetente:operação`), torna o envio idempotente |

Leem: `GET /conversations/{id}/messages` (participante; paginado, até 50 por página), `POST /reports` (participante). Gravam: `POST /conversations/{id}/messages` (participante, se `Messages/eligibility` permitir: os dois ativos e sem bloqueio).

### 16. `report` — denúncias
| Campo | Tipo | Observação |
| --- | --- | --- |
| reporter_user_id → user | int | |
| target_type | enum | `message`, `post`, `comment`, `profile`, `media`, `review` |
| target_id | text | |
| reason | enum | `spam`, `harassment`, `inappropriate`, `other` |
| description | text? | até 2.000 |
| target_snapshot | json? | cópia do conteúdo feita pelo servidor |
| status | enum | `pending`, `reviewing`, `resolved`, `rejected` |
| reviewer_user_id → user?, decision, reviewed_at | | análise do admin |

Leem: `GET /admin/reports`, `GET /admin/dashboard` (admin). Gravam: `POST /reports` (membro), `PUT /admin/reports/{id}` e `POST /admin/reports/{id}/remove-target` (admin).

### 17. `event_log` — auditoria
| Campo | Tipo | Observação |
| --- | --- | --- |
| user_id → user? | int | |
| action | text? | ex.: `login_locked`, mudança de status, decisão de denúncia |
| metadata | json? | |

Gravam: função `Quick Start/log_event` (login, recuperação), endpoints de admin de usuários e denúncias. Lê: `GET /logs/user/my_events` (dono; não usado pelo app).

### 18. `titulos` — catálogo legado
Campos `nome`, `categoria` (`filme`, `anime`, `game`, `livro`), `sinopse`, `ano`, `genero`, `status` (`rascunho`, `publicado`), `capa`. Endpoints do grupo `titulos` (`GET` público; `POST/PUT/PATCH/DELETE` com `Quick Start/enforce_role`). **O app atual não usa esta tabela**; o catálogo real é `media`.

## Funções compartilhadas

| Função | O que faz |
| --- | --- |
| `Security/require_current_session` | Recusa token de conta desativada ou com `session_version` antigo |
| `Messages/eligibility` | Diz se dois membros podem conversar: existe, está ativo, não é a mesma pessoa, sem bloqueio |
| `Lists/ensure_default_list`, `default_list_status`, `set_media_list_status` | Listas padrão e sincronização com o status da obra |
| `PostImages/create_post`, `update_post`, `verify_resource`, `queue_cleanup` | Publicação com imagem e fila de limpeza |
| `Quick Start/log_event`, `enforce_role`, `generate_magic_link` | Auditoria, papel (legado) e código de recuperação |

---
Fontes: `xano/table/*.xs` (18 arquivos), `xano/api/**/*.xs` (operações `db.*` e campo `auth` de cada endpoint), `xano/function/**/*.xs`, `openspec/specs/data-*`, `private-messaging`, `content-moderation`. Mapa extraído por leitura estática em 18/12/2026.
