"""carregamento-fotos-perfil: círculo de carregamento, prévia do avatar e nenhum aviso citando o provedor."""
import re
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.social import SocialState

ROOT = Path(__file__).resolve().parents[1]
PNG = b'\x89PNG\r\n\x1a\nimage-bytes'


class ProfileLoadingStateTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.state = rx.State(_reflex_internal_init=True).get_substate(SocialState.get_full_name().split('.'))
        self.state.user_id = 1
        self.state.session_token = 'fixture-session'
        self.state.profile = {'user_id': '1', 'username': 'member', 'display_name': 'Member',
                              'bio': '', 'avatar_url': '', 'banner_url': ''}

    async def stage_avatar(self, content):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                patch('Codeboxd_main.state.social.rx.get_upload_dir', return_value=Path(directory)):
            self.state.start_profile_avatar_staging()
            self.assertTrue(self.state.profile_avatar_staging)
            await self.state.stage_profile_avatar([SimpleNamespace(read=AsyncMock(return_value=content))])

    async def test_avatar_staging_shows_preview_without_provider_notice(self):
        await self.stage_avatar(PNG)
        self.assertFalse(self.state.profile_avatar_staging)
        self.assertRegex(self.state.profile_avatar_preview, r'^profiles/staged-avatar-[0-9a-f]{32}\.png$')
        self.assertEqual(self.state.notice, '')
        self.state.remove_staged_profile_avatar()
        self.assertEqual(self.state.profile_avatar_preview, '')

    async def test_invalid_avatar_still_turns_spinner_off(self):
        await self.stage_avatar(b'<svg/>')
        self.assertFalse(self.state.profile_avatar_staging)
        self.assertEqual(self.state.profile_avatar_preview, '')
        self.assertNotIn('Cloudinary', self.state.notice)

    async def test_banner_staging_flag_resets(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                patch('Codeboxd_main.state.social.rx.get_upload_dir', return_value=Path(directory)):
            self.state.start_profile_banner_staging()
            await self.state.stage_profile_banner([SimpleNamespace(read=AsyncMock(return_value=PNG), name='b.png')])
        self.assertFalse(self.state.profile_banner_staging)
        self.assertEqual(self.state.notice, '')

    async def test_saving_flag_resets_on_success_and_failure(self):
        form = {'username': 'member', 'display_name': 'Member', 'bio': ''}
        for call in (AsyncMock(side_effect=lambda method, path, data: {'user_id': 1, **data}),
                     AsyncMock(side_effect=APIError('falha simulada', 503))):
            self.state.start_profile_saving(form)
            self.assertTrue(self.state.profile_saving)
            with patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                    patch.object(SocialState, '_call', new=call):
                await self.state.save_profile(form)
            self.assertFalse(self.state.profile_saving)


class ProfileLoadingPageTests(unittest.TestCase):
    def test_editor_uses_spinners_and_no_text_mentions_provider(self):
        social = (ROOT / 'Codeboxd_main' / 'pages' / 'social.py').read_text(encoding='utf-8')
        self.assertIn('on_start=S.start_profile_avatar_staging', social)
        self.assertIn('on_start=S.start_profile_banner_staging', social)
        self.assertIn('on_submit=[S.start_profile_saving,S.save_profile]', social)
        self.assertIn("'Salvando…'", social)
        self.assertIn('image-loading-frame profile-banner-frame', social)
        for path in (ROOT / 'Codeboxd_main' / 'pages').glob('*.py'):
            if path.name == 'legal.py':  # a política de privacidade lista os provedores, como a LGPD exige
                continue
            text = path.read_text(encoding='utf-8')
            self.assertEqual(re.findall(r"['\"][^'\"]*Cloudinary[^'\"]*['\"]", text), [], path.name)
        state = (ROOT / 'Codeboxd_main' / 'state' / 'social.py').read_text(encoding='utf-8')
        self.assertNotRegex(state, r"self\.notice\s*=\s*['\"][^'\"]*Cloudinary")

    def test_picker_runs_start_event_before_upload(self):
        from Codeboxd_main.components.image_picker import image_picker
        field = image_picker('x_upload', SocialState.stage_profile_avatar, label='x',
                             on_start=SocialState.start_profile_avatar_staging)
        dropzone = field.children[1].children[0].children[0]
        hooks = ' '.join(h for prop in dropzone.special_props for h in (prop._var_data.hooks if prop._var_data else ()))
        self.assertIn('start_profile_avatar_staging', hooks)
        self.assertLess(hooks.index('start_profile_avatar_staging'), hooks.index('.stage_profile_avatar'))


if __name__ == '__main__':
    unittest.main()
