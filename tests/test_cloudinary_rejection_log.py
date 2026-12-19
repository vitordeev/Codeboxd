"""Recusa do Cloudinary vai para o log sem credenciais (corrigir-testes-colaborador-deploy)."""
import unittest

import httpx

from Codeboxd_main.services import cloudinary_uploads as cu


class RejectionLogTests(unittest.TestCase):
    def test_status_and_provider_message_are_logged_without_string_to_sign(self):
        response = httpx.Response(401, json={'error': {'message':
            "Invalid Signature abc123. String to sign - 'public_id=x&timestamp=1'."}})
        with self.assertLogs(cu.logger, 'WARNING') as logs:
            cu._log_rejection(response)
        line = logs.output[0]
        self.assertIn('status=401', line)
        self.assertIn('Invalid Signature', line)
        self.assertNotIn('public_id=x', line)

    def test_non_json_body_is_tolerated(self):
        with self.assertLogs(cu.logger, 'WARNING') as logs:
            cu._log_rejection(httpx.Response(500, text='erro'))
        self.assertIn('status=500', logs.output[0])


if __name__ == '__main__':
    unittest.main()
