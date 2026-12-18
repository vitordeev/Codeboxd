"""Blueprint do Render: só backend Reflex, sem segredos no repositório e com todas as variáveis do app."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _blueprint_text():
    return (ROOT / 'render.yaml').read_text(encoding='utf-8')


class RenderBlueprintTests(unittest.TestCase):
    def test_runs_backend_only_in_prod_on_render_port(self):
        text = _blueprint_text()
        self.assertIn('runtime: python', text)
        self.assertIn('startCommand: reflex run --env prod --backend-only --backend-host 0.0.0.0 --backend-port $PORT', text)
        self.assertIn('healthCheckPath: /ping', text)
        self.assertNotIn('docker', text.lower().replace('# ', ''))

    def test_secrets_have_no_values_and_secret_key_is_generated(self):
        text = _blueprint_text()
        for key in ('XANO_AUTH_URL', 'XANO_BASE_URL', 'XANO_SOCIAL_URL', 'TMDB_READ_TOKEN', 'DEEPL_API_KEY',
                    'SENDGRID_API_KEY', 'CLOUDINARY_API_KEY', 'CLOUDINARY_API_SECRET', 'REFLEX_DEPLOY_URL'):
            self.assertRegex(text, rf'- key: {key}\n\s+sync: false')
        self.assertRegex(text, r'- key: REFLEX_SECRET_KEY\n\s+generateValue: true')
        self.assertNotRegex(text, r'https?://(?!localhost)[^\s"]+')

    def test_every_variable_of_env_example_is_declared(self):
        example = (ROOT / '.env.example').read_text(encoding='utf-8')
        names = set(re.findall(r'^([A-Z][A-Z0-9_]*)=', example, re.M))
        declared = set(re.findall(r'- key: ([A-Z0-9_]+)', _blueprint_text()))
        self.assertEqual(names - declared, set())


if __name__ == '__main__':
    unittest.main()
