"""corrigir-achados-auditoria-seguranca: guarda de admin, leitura limitada, cota de envios, cookie e limites no Xano."""
import os
import re
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services import cloudinary_uploads as cu
from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.admin import AdminState

ROOT = Path(__file__).resolve().parents[1]
XANO = ROOT / 'xano'


class FakeUpload:
    def __init__(self):
        self.read = AsyncMock(return_value=b'\x89PNG\r\n\x1a\n' + b'0' * 10)


class AdminCoverGuardTests(unittest.IsolatedAsyncioTestCase):
    async def test_stage_catalog_cover_without_admin_reads_and_writes_nothing(self):
        state = rx.State(_reflex_internal_init=True).get_substate(AdminState.get_full_name().split('.'))
        fn = AdminState.event_handlers['stage_catalog_cover'].fn
        for denied in (rx.redirect('/admin/login'), False):
            upload = FakeUpload()
            with patch.object(AdminState, '_require_admin', new=AsyncMock(return_value=denied)), \
                 patch('pathlib.Path.write_bytes') as write:
                await fn(state, [upload], 'create')
            upload.read.assert_not_awaited()
            write.assert_not_called()
            self.assertEqual(state.catalog_create_cover_filename, '')


class BoundedReadTests(unittest.TestCase):
    def test_every_upload_handler_reads_at_most_limit(self):
        self.assertEqual(cu.UPLOAD_READ_LIMIT, cu.MAX_BYTES + 1)
        for name in ('state/admin.py', 'state/messages.py', 'state/social.py'):
            source = (ROOT / 'Codeboxd_main' / name).read_text(encoding='utf-8')
            self.assertNotRegex(source, r'files\[0\]\.read\(\)', name)
            self.assertIn('read(UPLOAD_READ_LIMIT)', source, name)


class UploadQuotaTests(unittest.TestCase):
    def setUp(self):
        cu._upload_history.clear()

    def tearDown(self):
        cu._upload_history.clear()

    def test_quota_blocks_after_limit_per_member_and_frees_after_window(self):
        with patch.dict(os.environ, {'CLOUDINARY_UPLOADS_PER_10MIN': '3'}), \
             patch.object(cu.time, 'monotonic', return_value=1000.0) as clock:
            for _ in range(3):
                cu._check_upload_quota(7); cu._record_upload(7)
            with self.assertRaises(APIError) as refused:
                cu._check_upload_quota(7)
            self.assertEqual(refused.exception.status, 429)
            cu._check_upload_quota(8)  # outro membro não é afetado
            clock.return_value = 1000.0 + cu.UPLOAD_WINDOW_SECONDS + 1
            cu._check_upload_quota(7)

    def test_zero_disables_and_default_is_twenty(self):
        with patch.dict(os.environ, {'CLOUDINARY_UPLOADS_PER_10MIN': '0'}):
            for _ in range(50):
                cu._record_upload(9)
            cu._check_upload_quota(9)
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(cu._upload_limit(), 20)


class CookieAndXanoContractTests(unittest.TestCase):
    def test_netlify_build_sets_secure_cookie(self):
        toml = (ROOT / 'netlify.toml').read_text(encoding='utf-8')
        env = toml.split('[build.environment]', 1)[1].split('[[', 1)[0]
        self.assertRegex(env, r'(?m)^COOKIE_SECURE\s*=\s*"true"')

    def test_write_endpoints_have_per_member_limits(self):
        cases = {
            'api/codeboxd/posts_POST.xs': ('$db.post.user_id == $auth.id', '$recent_posts < 5'),
            'api/codeboxd/comments_POST.xs': ('$db.comment.user_id == $auth.id', '$recent_comments < 10'),
            'api/codeboxd/reports_POST.xs': ('$db.report.reporter_user_id == $auth.id', '$recent_reports < 5'),
            'api/codeboxd/conversations_POST.xs': ('$db.conversation.user_low_id == $auth.id', '$recent_conversations < 10'),
            'api/authentication/auth/signup_POST.xs': ('$db.user.created_at > $rate_window_start', '$recent_signups < 20'),
        }
        for path, (where, check) in cases.items():
            text = (XANO / path).read_text(encoding='utf-8')
            self.assertIn(where, text, path)
            self.assertIn(f'precondition ({check})', text, path)
            block = text.split(f'precondition ({check})', 1)[1][:200]
            self.assertIn('toomanyrequests', block, path)
            # O limite vem antes da gravação.
            add = re.search(r'db\.add (post|comment|report|conversation|user)\b', text)
            if add:
                self.assertLess(text.index(f'precondition ({check})'), add.start(), path)

    def test_welcome_email_requires_admin_login(self):
        text = (XANO / 'api/authentication/message/send_welcome_email_POST.xs').read_text(encoding='utf-8')
        self.assertRegex(text, r'(?m)^\s*auth = "user"')
        stack = text.split('stack {', 1)[1]
        check = 'precondition ($actor != null && $actor.role == "admin" && $actor.account_status == "active")'
        self.assertIn(check, stack)
        self.assertLess(stack.index(check), stack.index('field_value = $input.user_id'))
        self.assertLess(stack.index(check), stack.index('util.send_email'))
        self.assertNotIn('function.run "Quick Start/enforce_role"', stack)


if __name__ == '__main__':
    unittest.main()
