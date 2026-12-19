import os
from urllib.parse import urlsplit

import reflex as rx

# Origens locais sempre aceitas quando o CORS é restrito (desenvolvimento).
LOCAL_ORIGINS = ('http://localhost:3030', 'http://localhost:3000', 'http://127.0.0.1:3030')


def cors_allowed_origins(environ=os.environ):
    """Origens aceitas pelo backend (HTTP e WebSocket /_event).

    Com REFLEX_DEPLOY_URL definido, aceita só a origem do frontend publicado e as
    locais. Sem a variável, retorna None e o Reflex mantém o padrão local ("*").
    """
    deploy_url = environ.get('REFLEX_DEPLOY_URL', '').strip()
    if not deploy_url:
        return None
    parts = urlsplit(deploy_url)
    if not parts.scheme or not parts.netloc:
        # Valor malformado: fecha nas origens locais em vez de liberar qualquer origem.
        return LOCAL_ORIGINS
    origin = f'{parts.scheme.lower()}://{parts.netloc.lower()}'
    return tuple(dict.fromkeys((origin, *LOCAL_ORIGINS)))


_cors = cors_allowed_origins()

config = rx.Config(
    app_name="Codeboxd_main",
    # O selo fixo "Built with Reflex" cobria conteúdo no celular (corrigir-ux-urgente-publico).
    show_built_with_reflex=False,
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
        rx.plugins.RadixThemesPlugin(),
    ],
    **({'cors_allowed_origins': list(_cors)} if _cors else {}),
)
