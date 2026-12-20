"""ocultar-contas-desativadas-comunidade: rotas públicas de perfil escondem contas desativadas."""
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / 'xano' / 'api' / 'codeboxd'


def lambdas(text):
    return [json.loads('"' + m + '"') for m in re.findall(r'code = "((?:[^"\\]|\\.)*)"', text)]


def run_js(code, env):
    """Executa o corpo de um api.lambda com $var simulado (requer node)."""
    prog = 'const $var = ' + json.dumps(env) + '; const $input = {}; console.log(JSON.stringify((() => {' + code + '})()));'
    return json.loads(subprocess.run(['node', '-e', prog], capture_output=True, text=True, check=True).stdout)


class ProfilesRouteContractTests(unittest.TestCase):
    def setUp(self):
        self.listing = (API / 'profiles_GET.xs').read_text(encoding='utf-8')
        self.single = (API / 'profiles_user_id_GET.xs').read_text(encoding='utf-8')

    def test_listing_queries_disabled_users_and_returns_only_visible(self):
        self.assertIn('$db.user.account_status == "disabled"', self.listing)
        self.assertIn('var.update $result { value = $visible_rows }', self.listing)
        self.assertIn('items: $visible_items, total: $visible_total', self.listing)
        self.assertNotIn('value = $rows }', self.listing)

    def test_single_profile_is_not_found_when_disabled(self):
        self.assertIn('$owner.account_status != "disabled"', self.single)
        self.assertEqual(self.single.count('error = "Perfil não encontrado."'), 2)
        self.assertLess(self.single.index('$owner.account_status'), self.single.index('db.query user_media_interaction'))

    def test_lambdas_filter_disabled_ids(self):
        try:
            subprocess.run(['node', '--version'], capture_output=True, check=True)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest('node indisponível')
        ls = lambdas(self.listing)
        ids, rows, visible, total = ls[0], ls[1], ls[4], ls[5]
        disabled = run_js(ids, {'disabled_rows': [{'id': 7}, {'id': 43}, {'id': 'x'}]})
        self.assertEqual(disabled, [7, 43])
        perfis = [{'user_id': 7}, {'user_id': 14}, {'user_id': 43}, {'user_id': 70}]
        self.assertEqual(run_js(rows, {'rows': perfis, 'disabled_ids': disabled}), [{'user_id': 14}, {'user_id': 70}])
        found = {'items': perfis, 'itemsTotal': 10}
        vis = run_js(visible, {'found': found, 'disabled_ids': disabled})
        self.assertEqual(vis, [{'user_id': 14}, {'user_id': 70}])
        self.assertEqual(run_js(total, {'found': found, 'visible_items': vis}), 8)


if __name__ == '__main__':
    unittest.main()
