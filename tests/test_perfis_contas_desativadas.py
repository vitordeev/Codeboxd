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
        self.assertIn('$db.user.account_status != "disabled"', self.listing)  # ocultar-perfis-orfaos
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
        # Usuários ativos 14 e 70; 7 e 43 desativados (fora da consulta); 13 é perfil órfão.
        shown = run_js(ids, {'visible_user_rows': [{'id': 14}, {'id': 70}, {'id': 'x'}]})
        self.assertEqual(shown, [14, 70])
        perfis = [{'user_id': 7}, {'user_id': 13}, {'user_id': 14}, {'user_id': 43}, {'user_id': 70}]
        self.assertEqual(run_js(rows, {'rows': perfis, 'visible_ids': shown}), [{'user_id': 14}, {'user_id': 70}])
        found = {'items': perfis, 'itemsTotal': 10}
        vis = run_js(visible, {'found': found, 'visible_ids': shown})
        self.assertEqual(vis, [{'user_id': 14}, {'user_id': 70}])
        self.assertEqual(run_js(total, {'found': found, 'visible_items': vis}), 7)


if __name__ == '__main__':
    unittest.main()
