"""renovar-robos-logo-readme: cenas SVG do robô, uso nas páginas e logo."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'


class RobosLogoTests(unittest.TestCase):
    def test_every_scene_exists_is_small_and_has_no_script(self):
        from Codeboxd_main.pages.login import ROBOS
        for cena in ROBOS:
            with self.subTest(cena=cena):
                path = ASSETS / 'robos' / f'robo-{cena}.svg'
                text = path.read_text(encoding='utf-8')
                self.assertLess(path.stat().st_size, 30 * 1024)
                self.assertTrue(text.startswith('<svg xmlns="http://www.w3.org/2000/svg"'))
                self.assertNotRegex(text, r'(?i)<script|on\w+=|href=')

    def test_robo_is_decorative_and_rejects_unknown_scene(self):
        from Codeboxd_main.pages.login import robo
        rendered = str(robo('feed'))
        self.assertIn('/robos/robo-feed.svg', rendered)
        self.assertIn('alt:""', rendered)
        self.assertIn('"aria-hidden":true', rendered)
        self.assertIn('width:"256"', rendered)  # atributo HTML, não CSS
        self.assertNotIn('css:', rendered)
        with self.assertRaises(ValueError):
            robo('inexistente')

    def test_pages_use_scenes_instead_of_old_png(self):
        pages = {p.name: p.read_text(encoding='utf-8') for p in (ROOT / 'Codeboxd_main' / 'pages').glob('*.py')}
        joined = '\n'.join(pages.values())
        self.assertNotIn('mascot.png', joined)
        self.assertNotIn('mascot-login.png', joined)
        for cena in ('busca', 'vazio', 'feed', 'listas', 'erro-404'):
            self.assertIn(f"robo('{cena}'", pages['social.py'])
        self.assertIn("robo('mensagens'", pages['messages.py'])
        self.assertIn('robo("admin"', pages['admin.py'])

    def test_logo_keeps_code_and_play_faces_and_favicon_is_ico(self):
        logo = (ASSETS / 'codeboxd-logo.svg').read_text(encoding='utf-8')
        self.assertEqual(len(re.findall(r'<polyline', logo)), 4)  # tampa, <, > e aresta
        self.assertIn('#f5c810', logo)
        self.assertEqual((ASSETS / 'favicon.ico').read_bytes()[:4], b'\x00\x00\x01\x00')


if __name__ == '__main__':
    unittest.main()
