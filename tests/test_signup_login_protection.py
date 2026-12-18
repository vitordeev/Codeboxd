"""Aceite dos documentos legais no cadastro, limite de tentativas de login e CORS.

Change proteger-cadastro-login-cors (18/12/2026). Lê as fontes .xs e executa o
lambda localmente; nada é publicado nem chamado no Xano.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from unittest.mock import AsyncMock, patch

import httpx
import reflex as rx

import rxconfig
from Codeboxd_main.services import api
from Codeboxd_main.state import session
from Codeboxd_main.state.session import SessionState

ROOT = Path(__file__).resolve().parents[1]
AUTH = ROOT / 'xano' / 'api' / 'authentication' / 'auth'


def read(path):
    return Path(path).read_text(encoding='utf-8')


class UserSchemaContractTests(unittest.TestCase):
    def test_user_has_optional_terms_and_login_limit_columns(self):
        table = read(ROOT / 'xano' / 'table' / 'user.xs')
        self.assertIn('text terms_version? filters=trim|max:20', table)
        self.assertIn('timestamp? terms_accepted_at?', table)
        self.assertIn('int login_failed_attempts?=0 filters=min:0|max:5', table)
        self.assertIn('timestamp? login_locked_until?', table)
        self.assertIn('guid = "M0EM0AsK4P4E02rc0P-b35cNp2E"', table)


class SignupContractTests(unittest.TestCase):
    def setUp(self):
        self.source = read(AUTH / 'signup_POST.xs')

    def test_signup_requires_acceptance_before_creating_anything(self):
        self.assertIn('bool terms_accepted', self.source)
        self.assertIn('text terms_version filters=trim|min:1|max:20', self.source)
        precondition = self.source.index('precondition ($input.terms_accepted == true)')
        self.assertLess(precondition, self.source.index('db.add user'))
        block = self.source[precondition:self.source.index('}', precondition)]
        self.assertIn('error_type = "inputerror"', block)
        self.assertIn('Termos de Uso', block)

    def test_signup_stores_version_and_timestamp_and_keeps_contract(self):
        self.assertIn('terms_version : $input.terms_version', self.source)
        self.assertIn('terms_accepted_at: now', self.source)
        self.assertIn('response = {authToken: $authToken, user_id: $user.id}', self.source)
        self.assertIn('guid = "urY15kLDHVGb4vbbHON3_u2xqTk"', self.source)


class LoginContractTests(unittest.TestCase):
    def setUp(self):
        self.source = read(AUTH / 'login_POST.xs')

    def test_lock_window_is_computed_outside_where(self):
        self.assertIn('var $lock_until_on_fail { value = now|add_secs_to_timestamp:900 }', self.source)
        self.assertNotIn('where =', self.source)

    def test_locked_account_skips_password_check_and_uses_generic_message(self):
        lock_check = self.source.index(
            'if ($locked_user.login_locked_until == null || $locked_user.login_locked_until <= now)')
        self.assertLess(lock_check, self.source.index('security.check_password'))
        self.assertEqual(self.source.count('error = "Invalid Credentials."'), 1)

    def test_failures_are_written_inside_transaction_before_failing_precondition(self):
        transaction = self.source.index('db.transaction')
        failing = self.source.index('precondition ($login_ok)')
        self.assertLess(transaction, failing)
        for write in ('data = {login_failed_attempts: $next_attempts}',
                      'data = {login_failed_attempts: 0, login_locked_until: $lock_until_on_fail}'):
            self.assertTrue(transaction < self.source.index(write) < failing, write)
        self.assertIn('elseif ($next_attempts >= 5)', self.source)
        self.assertIn('action: "login_locked"', self.source)

    def test_success_resets_counter_and_unknown_email_creates_no_state(self):
        self.assertIn('data = {login_failed_attempts: 0, login_locked_until: null}', self.source)
        self.assertIn('if ($user != null) {', self.source)
        self.assertLess(self.source.index('if ($user != null) {'), self.source.index('db.transaction'))

    def test_login_contract_is_preserved(self):
        self.assertIn('response = {authToken: $authToken, user_id: $user.id}', self.source)
        self.assertIn('guid = "RPh7b_INf_frBVRqjsK_ihO577M"', self.source)
        self.assertIn('error = "Operação não permitida."', self.source)
        self.assertLess(self.source.index('precondition ($login_ok)'),
                        self.source.index('security.create_auth_token'))

    @unittest.skipUnless(shutil.which('node'), 'Node necessário para executar o lambda do Xano')
    def test_next_attempt_lambda_treats_legacy_null_as_zero(self):
        code = json.loads(re.search(r'code = ("[^"\n]*login_failed_attempts[^\n]*")', self.source)[1])
        cases = [None, 0, 3, 4]
        script = ('const f = new Function("$input", "$var", ' + json.dumps(code) + ');'
                  'console.log(JSON.stringify(' + json.dumps(cases) +
                  '.map(n => f({}, {locked_user: {login_failed_attempts: n}}))));')
        output = subprocess.run([shutil.which('node'), '-e', script], capture_output=True, text=True,
                                timeout=30, check=True).stdout
        self.assertEqual(json.loads(output), [1, 1, 4, 5])


class SignupStateTests(unittest.IsolatedAsyncioTestCase):
    FORM = {'email': 'maria@example.com', 'password': 'example1', 'confirm_password': 'example1',
            'username': 'maria_1', 'name': 'Maria'}

    def setUp(self):
        self.state = rx.State(_reflex_internal_init=True).get_substate(SessionState.get_full_name().split('.'))

    async def run_signup(self, form, mock):
        with patch.dict(os.environ, {'XANO_SOCIAL_URL': 'https://example.com/api:social'}), \
                patch('Codeboxd_main.state.session.request', new=mock):
            async for _ in self.state._authenticate(form, True):
                pass

    async def test_signup_without_acceptance_is_refused_locally(self):
        mock = AsyncMock()
        await self.run_signup(dict(self.FORM), mock)
        mock.assert_not_awaited()
        self.assertEqual(self.state.error_message, session.TERMS_REQUIRED_MESSAGE)
        self.assertFalse(self.state.is_loading)

    async def test_signup_sends_acceptance_and_version(self):
        mock = AsyncMock(side_effect=[{'authToken': 'new-token'}, {'id': 7, 'role': 'member'}])
        await self.run_signup({**self.FORM, 'terms_accepted': 'on'}, mock)
        payload = mock.call_args_list[0].kwargs['data']
        self.assertIs(payload['terms_accepted'], True)
        self.assertEqual(payload['terms_version'], session.TERMS_VERSION)
        self.assertEqual(session.TERMS_VERSION, '2026-12-18')

    async def test_server_refusal_of_acceptance_has_friendly_message(self):
        refusal = api.APIError('Confira os dados informados.', 400,
                               detail='É preciso aceitar os Termos de Uso e a Política de Privacidade.')
        await self.run_signup({**self.FORM, 'terms_accepted': 'on'}, AsyncMock(side_effect=refusal))
        self.assertEqual(self.state.error_message, session.TERMS_REQUIRED_MESSAGE)

    async def test_other_signup_refusal_keeps_existing_message(self):
        await self.run_signup({**self.FORM, 'terms_accepted': 'on'},
                              AsyncMock(side_effect=api.APIError('Confira os dados informados.', 400)))
        self.assertEqual(self.state.error_message, 'E-mail ou nome de usuário indisponível.')

    async def test_locked_login_keeps_generic_message(self):
        with patch('Codeboxd_main.state.session.request',
                   new=AsyncMock(side_effect=api.APIError('Denied', 403, detail='Invalid Credentials.'))):
            async for _ in self.state._authenticate({'email': 'maria@example.com', 'password': 'example1'}, False):
                pass
        self.assertEqual(self.state.error_message, 'E-mail ou senha inválidos.')


class TransportDetailTests(unittest.IsolatedAsyncioTestCase):
    async def test_api_error_keeps_service_message_as_detail_only(self):
        client = AsyncMock()
        client.request.return_value = httpx.Response(400, json={'code': 'ERROR_CODE_INPUT_ERROR',
                                                                'message': 'É preciso aceitar os Termos de Uso.'})
        context = AsyncMock()
        context.__aenter__.return_value = client
        with patch.dict(os.environ, {'XANO_AUTH_URL': 'https://example.com/api:auth'}), \
                patch.object(api.httpx, 'AsyncClient', return_value=context):
            with self.assertRaises(api.APIError) as caught:
                await api.request('POST', '/auth/signup', group='auth', data={})
        self.assertEqual(str(caught.exception), 'Confira os dados informados.')
        self.assertEqual(caught.exception.detail, 'É preciso aceitar os Termos de Uso.')


class SignupPageTests(unittest.TestCase):
    def test_checkbox_is_required_not_prechecked_and_links_open_new_tab(self):
        source = read(ROOT / 'Codeboxd_main' / 'pages' / 'account.py')
        self.assertIn("rx.el.input(type='checkbox', name='terms_accepted', required=True, default_checked=False)",
                      source)
        self.assertIn("' Li e aceito os '", source)
        for href in ('/termos', '/privacidade'):
            self.assertIn(f"href='{href}', target='_blank', rel='noopener noreferrer'", source)


class CorsConfigTests(unittest.TestCase):
    def test_without_deploy_url_keeps_reflex_default(self):
        self.assertIsNone(rxconfig.cors_allowed_origins({}))

    def test_deploy_url_restricts_to_frontend_and_local_origins(self):
        self.assertEqual(rxconfig.cors_allowed_origins({'REFLEX_DEPLOY_URL': ' https://Codeboxd.netlify.app/ '}),
                         ('https://codeboxd.netlify.app', 'http://localhost:3030', 'http://localhost:3000',
                          'http://127.0.0.1:3030'))

    def test_malformed_deploy_url_fails_closed_to_local(self):
        self.assertEqual(rxconfig.cors_allowed_origins({'REFLEX_DEPLOY_URL': 'codeboxd.netlify.app'}),
                         rxconfig.LOCAL_ORIGINS)


if __name__ == '__main__':
    unittest.main()
