## Decisions

- **Limites no Xano:** a mesma técnica do limite de mensagens. Calcula `now - 60 s` fora do `where`, conta os registros do próprio membro e, no limite, responde `toomanyrequests` (429) com mensagem em português. O app já mostra os 429 de escrita como "Muitas solicitações…" e não repete escritas.
- **Cadastro:** chega ao Xano pelo IP do Render, então não dá para limitar por IP. O teto global de 20 contas por minuto impede cadastro em massa sem atrapalhar o uso normal.
- **Uploads:**
  - o limite fica em memória no processo, que roda com 1 worker sem Redis, contando só os envios aceitos pelo Cloudinary, e é configurável por `CLOUDINARY_UPLOADS_PER_10MIN` (0 desliga);
  - os arquivos são lidos com `read(5 MB + 1)`, e as validações de tamanho que já existem recusam o excesso.
- **Admin:** `stage_catalog_cover` chama `_require_admin()` antes de qualquer leitura.
- **Boas-vindas:** `auth = "user"` mais `Quick Start/enforce_role` admin, sem apagar o endpoint (mais fácil de reverter).
- **Cookie:** `COOKIE_SECURE` vai para `[build.environment]` do `netlify.toml`. O `secure:!0` é conferido no bundle publicado.

## Risks / Trade-offs

- [Um membro legítimo atinge o limite] → os limites ficam bem acima do uso normal, e a mensagem explica quanto tempo esperar.
- [Teto global de cadastro durante um pico de divulgação] → 20 por minuto, ajustável no Xano.
