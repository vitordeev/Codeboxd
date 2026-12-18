# Publicar o backend do Codeboxd no Render

O Render roda só o backend Python do Reflex. O frontend estático fica na Netlify (ver `DEPLOY_NETLIFY.md`).

## Ordem

1. **Render:** em *New → Blueprint*, conecte o repositório. O `render.yaml` cria o serviço `codeboxd-backend` (Python nativo, sem Docker, plano gratuito).
2. **Variáveis:** no painel do serviço, preencha os valores marcados como pendentes, com os mesmos valores do seu `.env` local: `XANO_AUTH_URL`, `XANO_BASE_URL`, `XANO_SOCIAL_URL`, `TMDB_READ_TOKEN`, `DEEPL_API_KEY`, `SENDGRID_API_KEY`, `SENDGRID_FROM`, `LIBRARY_PAGINATION_ENABLED`, `DEFAULT_LIST_IDENTITY_ENABLED`, `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`, `CLOUDINARY_POST_IMAGES_CONTRACT_READY`. `REFLEX_SECRET_KEY` é gerada pelo Render; não troque depois, ou todas as sessões caem. As flags Cloudinary de upload, avatar e capa manual já vêm `true`, e `COOKIE_SECURE` vem `true`.
3. **URL do backend:** quando o deploy terminar, abra `https://<servico>.onrender.com/ping`; deve responder `true`. Anote essa URL.
4. **Netlify:** configure `REFLEX_API_URL` com a URL do Render e publique o site (ver `DEPLOY_NETLIFY.md`).
5. **Origem do frontend:** volte ao Render e preencha `REFLEX_DEPLOY_URL` com a URL `https://<site>.netlify.app`. Sem isso o backend recusa o WebSocket do site.

## Limites

- O plano gratuito hiberna sem tráfego; a primeira visita depois disso leva mais tempo.
- O disco é temporário. Nenhum arquivo do usuário depende dele: posts, avatares, banners e capas manuais vão para o Cloudinary.
- Nunca coloque valores secretos no `render.yaml`.
