"""proteger-rotas-legadas-titulos: escrita em titulos exige admin ativo antes de gravar."""
import re
import unittest
from pathlib import Path

XANO = Path(__file__).resolve().parents[1] / 'xano'
CHECK = 'precondition ($actor != null && $actor.role == "admin" && $actor.account_status == "active")'
ROTAS = {
    'api/titulos/titulos_POST.xs': 'db.add titulos',
    'api/titulos/titulos/titulos_id_PUT.xs': 'db.edit titulos',
    'api/titulos/titulos/titulos_id_PATCH.xs': 'db.patch titulos',
    'api/titulos/titulos/titulos_id_DELETE.xs': 'db.del titulos',
}


class TitulosLegadoAdminTests(unittest.TestCase):
    def test_write_routes_check_active_admin_before_writing(self):
        for path, write in ROTAS.items():
            with self.subTest(path=path):
                text = (XANO / path).read_text(encoding='utf-8')
                self.assertRegex(text, r'(?m)^\s*auth = "user"')
                stack = text.split('stack {', 1)[1]
                self.assertIn('field_value = $auth.id', stack)
                self.assertIn(CHECK, stack)
                self.assertLess(stack.index(CHECK), stack.index(write))
                self.assertNotIn('function.run "Quick Start/enforce_role"', stack)

    def test_no_api_route_relies_on_quick_start_enforce_role(self):
        users = [p for p in (XANO / 'api').rglob('*.xs')
                 if re.search(r'function\.run "Quick Start/enforce_role"', p.read_text(encoding='utf-8'))]
        self.assertEqual(users, [])


if __name__ == '__main__':
    unittest.main()
