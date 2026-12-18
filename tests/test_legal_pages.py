"""Termos de Uso e Política de Privacidade (publicar-documentos-legais-headers, 18/12/2026)."""
import ast
from pathlib import Path
import unittest

from Codeboxd_main.pages import legal
from Codeboxd_main.state.session import TERMS_VERSION

ROOT = Path(__file__).resolve().parents[1]


def _text(sections):
    return ' '.join(' '.join((title, *paragraphs, *items)) for title, paragraphs, items in sections)


class LegalPagesTest(unittest.TestCase):
    def test_version_matches_signup_acceptance(self):
        self.assertEqual(legal.LEGAL_VERSION, TERMS_VERSION)

    def test_routes_registered_with_titles(self):
        tree = ast.parse((ROOT / 'Codeboxd_main' / 'Codeboxd_main.py').read_text(encoding='utf-8'))
        routes = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, 'attr', '') == 'add_page':
                kw = {k.arg: k.value for k in node.keywords}
                if 'route' in kw:
                    routes[kw['route'].value] = (node.args[0].id if node.args and isinstance(node.args[0], ast.Name) else None,
                                                 getattr(kw.get('title'), 'value', None))
        self.assertEqual(routes['/termos'], ('terms_page', 'Termos de Uso | Codeboxd'))
        self.assertEqual(routes['/privacidade'], ('privacy_page', 'Política de Privacidade | Codeboxd'))

    def test_privacy_key_sections(self):
        text = _text(legal.PRIVACY_SECTIONS)
        for needle in ('Dados coletados', 'bases legais', 'Xano', 'Cloudinary', 'SendGrid', 'TMDB', 'DeepL',
                       'Netlify', 'Render', 'Transferência internacional', 'Retenção', 'art. 15',
                       'codeboxd_auth', '24 horas', 'art. 18', 'portabilidade', '15 dias',
                       '[E-MAIL DE CONTATO]', '[NOME DO ENCARREGADO]', 'hash', 'mensagens privadas'):
            self.assertIn(needle, text)

    def test_terms_key_sections(self):
        text = _text(legal.TERMS_SECTIONS)
        for needle in ('Objeto', 'Cadastro', 'Conduta proibida', 'propriedade intelectual', 'licença',
                       'Moderação', 'Denúncias', 'Bloqueio', 'banimento', 'Mensagens privadas',
                       'Limitação de responsabilidade', 'Alterações', 'legislação brasileira'):
            self.assertIn(needle, text)

    def test_pages_render_with_version_and_review_note(self):
        for page in (legal.terms_page, legal.privacy_page):
            rendered = str(page().render())
            self.assertIn(legal.LEGAL_VERSION, rendered)
            # O render escapa acentos como \\u00e3.
            self.assertIn('Modelo sujeito a revis', rendered)
            self.assertIn('to:"/termos"', rendered)

    def test_footer_links(self):
        source = (ROOT / 'Codeboxd_main' / 'pages' / 'social.py').read_text(encoding='utf-8')
        footer = source[source.index('rx.el.footer('):source.index("class_name='site-footer'")]
        self.assertIn("rx.el.a('Termos de Uso', href='/termos')", footer)
        self.assertIn("rx.el.a('Privacidade', href='/privacidade')", footer)

    def test_standalone_xano_script_removed(self):
        self.assertFalse((ROOT / 'test_xano.py').exists())


if __name__ == '__main__':
    unittest.main()
