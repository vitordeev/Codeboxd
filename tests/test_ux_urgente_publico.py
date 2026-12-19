"""corrigir-ux-urgente-publico: busca sem perda de letras, denunciar discreto, textos, selo e 404."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOCIAL = (ROOT / 'Codeboxd_main/pages/social.py').read_text(encoding='utf-8')
MESSAGES = (ROOT / 'Codeboxd_main/pages/messages.py').read_text(encoding='utf-8')


class SearchFieldTests(unittest.TestCase):
    def test_main_search_is_not_controlled_per_keystroke(self):
        from Codeboxd_main.pages.social import discovery_page
        page = str(discovery_page().render())
        start = page.index('name:"query"')
        field = page[page.rfind("{'name'", 0, start):page.index('}', start)]
        self.assertIn('defaultValue', field)
        self.assertNotIn('onChange', field)
        line = next(l for l in SOCIAL.splitlines() if "name='query'" in l and 'Pesquisar filmes' in l)
        self.assertIn('default_value=S.search_term', line)
        self.assertNotIn('on_change', line)


class ReportButtonTests(unittest.TestCase):
    def test_report_buttons_are_quiet_and_profile_needs_login(self):
        for label in ('Denunciar obra', 'Denunciar perfil'):
            line = next(l for l in SOCIAL.splitlines() if f"'{label}'" in l)
            self.assertIn("quiet-button report-link", line, label)
            self.assertNotRegex(line, rf"[,(]button\('{label}'", label)
            self.assertIn('S.is_authenticated', line, label)


class CopyTests(unittest.TestCase):
    def test_texts_follow_current_rules_and_spelling(self):
        for old in ('segue e te segue', 'vocês dois seguem'):
            self.assertNotIn(old, MESSAGES)
        self.assertIn('Conversas privadas com outros membros.', MESSAGES)
        for old in ('servico de distribuicao', 'filme, serie,', 'catalogo...', 'da publicacao', 'Previa da', "'Enviar report'"):
            self.assertNotIn(old, SOCIAL)
        self.assertIn("'Enviar denúncia'", SOCIAL)


class BadgeAnd404Tests(unittest.TestCase):
    def test_badge_is_disabled(self):
        import rxconfig
        self.assertIs(rxconfig.config.show_built_with_reflex, False)

    def test_custom_404_page_is_registered_in_portuguese(self):
        from Codeboxd_main.pages.social import not_found_page
        page = str(not_found_page().render()).encode().decode('unicode_escape').encode('latin-1', 'backslashreplace').decode('unicode_escape')
        self.assertIn('Esta página não existe.', page)
        self.assertIn('Ir para o início', page)
        self.assertNotIn('Page not found', page)
        app_src = (ROOT / 'Codeboxd_main/Codeboxd_main.py').read_text(encoding='utf-8')
        self.assertIn('app.add_page(not_found_page, route="404"', app_src)


if __name__ == '__main__':
    unittest.main()
