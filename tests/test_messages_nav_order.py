"""Menu principal: Mensagens aparece antes de Perfil (pedido do usuário em 18/12/2026)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MessagesNavOrderTests(unittest.TestCase):
    def test_messages_link_comes_before_profile_in_main_nav(self):
        source = (ROOT / 'Codeboxd_main' / 'pages' / 'social.py').read_text(encoding='utf-8')
        nav = source[source.index('rx.el.nav('):source.index("aria_label='Navegação principal'")]
        order = [label for label in re.findall(r"'(Início|Feed|Listas|Mensagens|Perfil)'", nav)]
        self.assertEqual(order, ['Início', 'Feed', 'Listas', 'Mensagens', 'Perfil'])
        # Mensagens continua visível só para quem está logado.
        self.assertIn("rx.cond(S.is_authenticated,rx.el.a('Mensagens'", nav)


if __name__ == '__main__':
    unittest.main()
