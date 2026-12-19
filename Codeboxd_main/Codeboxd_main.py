"""CodeBoxd application routes for the current authentication milestone."""

import reflex as rx

from .pages.login import HEAD_COMPONENTS, login_page
from .pages.admin import admin_login_page, admin_dashboard_page, admin_users_page, admin_catalog_page, admin_reports_page
from .pages.admin_demo import admin_demo_page
from .pages.account import account_page, signup_page, password_reset_page
from .state.auth_state import AuthState
from .state.admin import AdminState
from .state.social import SocialState
from .services.catalog import catalog_connection_pool
from .services.api import api_connection_pool
from .pages.messages import inbox_page, conversation_page
from .pages.legal import terms_page, privacy_page
from .state.messages import MessagesState
from .pages.social import discovery_page, media_page, library_page, community_page, profile_page, feed_page, lists_page, not_found_page


class State(rx.State):
    """The app state."""


def index() -> rx.Component:
    # Redireciona a raiz do site direto pro login por enquanto.
    return rx.fragment(
        rx.script("window.location.href = '/login'"),
    )


def protected_admin() -> rx.Component:
    return rx.cond(AdminState.is_admin, admin_dashboard_page(), rx.center("Verificando acesso…", min_height="100vh"))


app = rx.App(head_components=HEAD_COMPONENTS, html_lang="pt-BR")
app.register_lifespan_task(catalog_connection_pool)
app.register_lifespan_task(api_connection_pool)
app.add_page(discovery_page, route="/", on_load=SocialState.visit('home'))
# load_relations: bloqueios (e seguir, quando o menu da foto precisa) para o menu
# de ações da foto de perfil (bloquear-membros-menu-perfil, 18/12/2026).
app.add_page(login_page, route="/login")
app.add_page(not_found_page, route="404", title="Página não encontrada | Codeboxd")
app.add_page(admin_login_page, route="/admin/login", title="Acesso administrativo | Codeboxd",
             on_load=AuthState.guard_admin_login)
app.add_page(signup_page, route="/cadastro")
app.add_page(terms_page, route="/termos", title="Termos de Uso | Codeboxd")
app.add_page(privacy_page, route="/privacidade", title="Política de Privacidade | Codeboxd")
app.add_page(password_reset_page, route="/redefinir-senha",
             on_load=AuthState.enter_password_reset_page)
app.add_page(profile_page, route="/perfil/[profile_id]",
             on_load=[SocialState.visit('profile'), SocialState.load_relations(False)])
app.add_page(profile_page, route="/conta",
             on_load=[SocialState.visit('profile'), SocialState.load_relations(False)])
app.add_page(media_page, route="/obra/[media_id]", on_load=SocialState.visit('media'))
app.add_page(media_page, route="/obra", on_load=SocialState.visit('external'))
app.add_page(library_page, route="/biblioteca", on_load=SocialState.visit('library'))
app.add_page(community_page, route="/comunidade",
             on_load=[SocialState.visit('community'), SocialState.load_relations(False)])
app.add_page(feed_page, route="/feed",
             on_load=[SocialState.visit('feed'), SocialState.load_relations(True)])
app.add_page(lists_page, route="/listas", on_load=SocialState.visit('lists'))
app.add_page(inbox_page, route="/mensagens",
             on_load=[MessagesState.load_inbox, SocialState.load_relations(True)],
             title="Mensagens | Codeboxd")
app.add_page(conversation_page, route="/mensagens/[conversa_id]",
             on_load=[MessagesState.load_conversation, MessagesState.load_inbox,
                      SocialState.load_relations(True)],
             title="Conversa | Codeboxd")
app.add_page(protected_admin, route="/admin", on_load=AdminState.load_dashboard)
app.add_page(admin_users_page, route="/admin/users", on_load=AdminState.guard_users_page,
             title="Usuários | Administração | Codeboxd")
app.add_page(lambda: admin_catalog_page("movie"), route="/admin/catalog/movies",
             on_load=AdminState.load_catalog_movies, title="Filmes | Administração | Codeboxd")
app.add_page(lambda: admin_catalog_page("series"), route="/admin/catalog/series",
             on_load=AdminState.load_catalog_series, title="Séries | Administração | Codeboxd")
app.add_page(lambda: admin_catalog_page("book"), route="/admin/catalog/books",
             on_load=AdminState.load_catalog_books, title="Livros | Administração | Codeboxd")
app.add_page(lambda: admin_catalog_page("anime"), route="/admin/catalog/anime",
             on_load=AdminState.load_catalog_anime, title="Animes | Administração | Codeboxd")
app.add_page(admin_demo_page, route="/admin/demo", title="Amostra fictícia | Administração | Codeboxd")
app.add_page(admin_reports_page, route="/admin/reports", on_load=AdminState.load_reports,
             title="Reports | Administração | Codeboxd")
