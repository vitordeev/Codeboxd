## Decisão

Usar reescrita (status 200) e não redirecionamento. O Netlify só aplica a regra quando nenhum arquivo estático corresponde ao caminho, porque ela não usa `force = true`; assim `/feed`, `/admin/users` e os assets continuam servidos diretamente.

Destino `/404.html` em vez de `/__spa-fallback.html`: `reflex/utils/build.py` copia o fallback SPA (ou `index.html`, se ele faltar) para `404.html`, garantindo o arquivo em toda exportação.

## Riscos

- Caminhos realmente inexistentes passam a responder 200 com a página do app; a tela de não encontrado continua sendo decidida no cliente. Aceitável para SPA.
- Validação real só é possível depois do deploy (tarefa 3.2 de `preparar-deploy-netlify`).
