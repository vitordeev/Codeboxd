"""Headers de segurança do Netlify (publicar-documentos-legais-headers, 18/12/2026)."""
from pathlib import Path
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class NetlifyHeadersTest(unittest.TestCase):
    def setUp(self):
        self.config = tomllib.loads((ROOT / 'netlify.toml').read_text(encoding='utf-8'))

    def test_security_headers_for_every_path(self):
        rules = [h for h in self.config['headers'] if h['for'] == '/*']
        self.assertEqual(len(rules), 1)
        values = rules[0]['values']
        self.assertEqual(values['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(values['X-Frame-Options'], 'DENY')
        self.assertEqual(values['Referrer-Policy'], 'strict-origin-when-cross-origin')
        self.assertEqual(values['Strict-Transport-Security'], 'max-age=31536000; includeSubDomains')
        self.assertIn('camera=(self)', values['Permissions-Policy'])
        csp = values['Content-Security-Policy-Report-Only']
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn('wss:', csp)
        self.assertNotIn('Content-Security-Policy', values)

    def test_build_and_redirects_intact(self):
        self.assertEqual(self.config['build']['command'],
                         'python -m pip install -r requirements.txt && python tools/netlify_build.py')
        self.assertEqual(self.config['build']['publish'], '.web/build/client')
        self.assertEqual(self.config['build']['environment']['PYTHON_VERSION'], '3.12')
        self.assertEqual(self.config['redirects'], [{'from': '/*', 'to': '/404.html', 'status': 200}])


if __name__ == '__main__':
    unittest.main()
