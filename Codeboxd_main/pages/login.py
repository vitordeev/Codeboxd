"""Tela de login do painel admin do CodeBoxd.

Convertida do mockup HTML/Tailwind fornecido, mantendo as mesmas classes
Tailwind e a ilustração SVG original dos mascotes. Os campos de e-mail/senha
e o botão de submit são conectados ao AuthState (services/xano_client via auth_post).
"""

import reflex as rx

from ..state.auth_state import AuthState
from ..password_input import password_input

# ---------------------------------------------------------------------------
# Head components: Tailwind CDN + config + fonte Inter + CSS customizado.
# Importe HEAD_COMPONENTS no Codeboxd_main.py e passe em rx.App(head_components=...).
# ---------------------------------------------------------------------------

TAILWIND_CONFIG_JS = """
tailwind.config = {
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
      colors: {
        brand: {
          yellow: '#F5B300',
          yellowHover: '#e0a400',
          dark: '#030303',
          cardBorder: '#232323',
          muted: '#7E7E7E',
          subtle: '#666666',
          inputBg: '#080808',
          inputBorder: '#1c1c1c',
        }
      }
    }
  }
}
"""

CUSTOM_CSS = """
body {
  background-color: #000000;
  color: #ffffff;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
.form-input-custom {
  background-color: #060606;
  border: 1px solid #1e1e1e;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.form-input-custom:focus {
  outline: none;
  border-color: #F5B300;
  box-shadow: 0 0 0 1px #F5B300;
}
.custom-checkbox {
  appearance: none;
  -webkit-appearance: none;
  background-color: transparent;
  border: 1.5px solid #666666;
  border-radius: 4px;
  width: 15px;
  height: 15px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  position: relative;
}
.custom-checkbox:checked {
  background-color: transparent;
  border-color: #d1d5db;
}
.custom-checkbox:checked::after {
  content: '';
  display: block;
  width: 4px;
  height: 8px;
  border: solid #ffffff;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
  margin-bottom: 2px;
}
"""

HEAD_COMPONENTS = [
    rx.el.link(rel="icon", type="image/svg+xml", href=rx.asset("codeboxd-logo.svg")),
    rx.el.link(rel="stylesheet", href="/codeboxd.css"),
    rx.el.script(src=rx.asset("catalog-rail-drag.js"), defer=True),
    rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
    rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
    rx.el.link(
        rel="stylesheet",
        href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
    ),
    rx.el.style(CUSTOM_CSS),
    rx.el.link(rel="stylesheet", href=rx.asset("codeboxd-visual.css")),
]


# ---------------------------------------------------------------------------
# Ilustração dos mascotes (SVG original, convertido 1:1)
# ---------------------------------------------------------------------------

ROBOS = ("busca", "boas-vindas", "cadastro", "feed", "mensagens", "listas",
         "perfil", "curtir", "vazio", "erro-404", "admin")


def robo(cena: str, *, classe: str = "empty-robo") -> rx.Component:
    """Cena decorativa do robô (renovar-robos-logo-readme): SVG com espaço reservado."""
    if cena not in ROBOS:
        raise ValueError(f"cena de robô desconhecida: {cena}")
    return rx.el.img(
        src=f"/robos/robo-{cena}.svg",
        alt="",
        aria_hidden=True,
        custom_attrs={"width": "256", "height": "262"},
        class_name=classe,
    )


def auth_mascot(*, login: bool = False) -> rx.Component:
    """Render the shared decorative mascot for authentication pages."""
    return robo("boas-vindas" if login else "cadastro", classe="w-[215px] max-w-full h-auto")


def _logo_icon() -> rx.Component:
    """Shared mark reproduced from the project's original visual references."""
    return rx.el.img(
        src=rx.asset("codeboxd-logo.svg"),
        alt="",
        aria_hidden=True,
        custom_attrs={"width": "44", "height": "50"},
        class_name="brand-icon w-10 h-10 flex-shrink-0",
    )


# ---------------------------------------------------------------------------
# Página de login
# ---------------------------------------------------------------------------

def login_page() -> rx.Component:
    return rx.el.div(
        rx.el.main(
            # ---- Coluna esquerda: marca + ilustração ----
            rx.el.section(
                rx.el.div(
                    rx.el.a(
                        _logo_icon(),
                        rx.el.span("codeboxd", class_name="text-2xl font-bold tracking-tight text-[#F5B300] font-sans"),
                        href="/",
                        aria_label="Voltar para a página inicial do Codeboxd",
                        class_name="flex items-center gap-3 mb-12 sm:mb-16",
                    ),
                    rx.el.h1(
                        "Suas histórias.", rx.el.br(),
                        "Sua comunidade.", rx.el.br(),
                        "CodeBoxd.",
                        class_name="text-3xl sm:text-4xl lg:text-[42px] font-bold leading-[1.18] tracking-tight text-white mb-6",
                    ),
                    rx.el.p(
                        "Um lugar para quem ama filmes, séries, animes e livros. "
                        "Descubra, registre e compartilhe suas próximas histórias.",
                        class_name="text-[13px] sm:text-[14px] leading-relaxed text-[#7e7e7e] max-w-[420px] font-normal",
                    ),
                ),
                rx.el.div(auth_mascot(login=True), class_name="mt-8 pt-4 flex justify-center"),
                class_name="codeboxd-login-story flex-1 flex flex-col justify-between max-w-[500px]",
            ),
            # ---- Coluna direita: formulário de login ----
            rx.el.section(
                rx.el.header(
                    rx.el.h2("Entre na sua conta", class_name="text-xl sm:text-2xl font-bold tracking-tight text-white mb-2"),
                    rx.el.p("Bem-vindo de volta ao CodeBoxd", class_name="text-[13px] text-[#787878] font-normal"),
                    class_name="mb-8",
                ),
                rx.el.form(
                    rx.el.div(
                        rx.el.label("E-mail", class_name="block text-[13px] text-[#7e7e7e] mb-2 font-normal", html_for="email"),
                        rx.el.input(
                            id="email",
                            name="email",
                            type="email",
                            required=True,
                            auto_complete="email",
                            class_name="form-input-custom w-full h-12 px-4 rounded-xl text-white text-sm focus:ring-0",
                        ),
                    ),
                    rx.el.div(
                        rx.el.label("Senha", class_name="block text-[13px] text-[#7e7e7e] mb-2 font-normal", html_for="password"),
                        password_input(
                            id="password",
                            name="password",
                            required=True,
                            auto_complete="current-password",
                            class_name="form-input-custom w-full h-12 px-4 rounded-xl text-white text-sm focus:ring-0",
                        ),
                    ),
                    rx.el.div(
                        rx.el.label(
                            rx.el.span("Manter-me conectado"),
                            rx.el.input(type="checkbox", name="remember", default_checked=True, class_name="custom-checkbox"),
                            class_name="flex items-center gap-2.5 cursor-pointer select-none text-[#808080] font-normal hover:text-gray-300",
                        ),
                        rx.el.a("Criar conta", href="/cadastro", class_name="text-[#F5B300] hover:underline font-medium"),
                        class_name="flex items-center justify-between text-xs sm:text-[13px] pt-1",
                    ),
                    rx.el.a("Esqueci minha senha", href="/redefinir-senha",
                            class_name="block text-xs sm:text-[13px] text-[#F5B300] hover:underline"),
                    rx.el.a("Acesso administrativo", href="/admin/login",
                            class_name="block text-xs sm:text-[13px] text-[#9b8b50] hover:text-[#F5B300] hover:underline"),
                    rx.cond(
                        AuthState.error_message != "",
                        rx.el.p(AuthState.error_message, class_name="text-[13px] text-red-500 pt-1"),
                    ),
                    rx.el.div(
                        rx.el.button(
                            rx.el.svg(
                                rx.el.svg.path(d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"),
                                rx.el.svg.polyline(points="10 17 15 12 10 7"),
                                rx.el.svg.line(x1="15", x2="3", y1="12", y2="12"),
                                class_name="w-4 h-4 stroke-[2.5]",
                                fill="none", stroke="currentColor",
                                stroke_linecap="round", stroke_linejoin="round",
                                view_box="0 0 24 24",
                            ),
                            rx.el.span(rx.cond(AuthState.is_loading, "Entrando...", "Entrar")),
                            type="submit",
                            disabled=AuthState.is_loading,
                            class_name="w-full h-12 bg-[#F5B300] hover:bg-[#e0a400] text-black font-semibold text-[14px] rounded-xl flex items-center justify-center gap-2 transition-colors duration-150 active:scale-[0.99] shadow-sm",
                        ),
                        class_name="pt-3",
                    ),
                    rx.el.div(
                        rx.el.div(
                            rx.el.p(
                                "Seu próximo filme favorito pode começar com uma boa conversa.",
                                class_name="text-[11px] leading-relaxed text-[#595959]",
                            ),
                            class_name="border border-[#222222] rounded-2xl px-5 py-3.5 bg-[#030303]/60 text-center",
                        ),
                        class_name="pt-6",
                    ),
                    on_submit=AuthState.login,
                    class_name="space-y-5",
                ),
                class_name="codeboxd-login-panel flex-1 flex flex-col justify-center max-w-[450px] w-full mt-4 md:mt-0",
            ),
            class_name="codeboxd-login-layout w-full max-w-[1100px] min-h-[640px] flex flex-col md:flex-row items-stretch justify-between gap-12 lg:gap-20 py-8 px-4 sm:px-8",
        ),
        class_name="codeboxd-login-page bg-black text-white min-h-screen flex items-center justify-center p-4 sm:p-8 selection:bg-yellow-500 selection:text-black",
    )
