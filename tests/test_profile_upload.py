"""Banner de perfil: preparo sem disco, falha preservando o anterior e leitura legada."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.social import SocialState


class ProfileUploadTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.state = rx.State(_reflex_internal_init=True).get_substate(SocialState.get_full_name().split('.'))
        self.state.user_id = 1
        self.state.profile = {'user_id': '1', 'username': 'member', 'display_name': 'Member',
                              'bio': '', 'avatar_url': '', 'banner_url': 'https://old.example/banner.png'}
        self.image = SimpleNamespace(read=AsyncMock(return_value=b'\x89PNG\r\n\x1a\nimage-bytes'))

    async def test_staged_banner_never_writes_to_upload_dir_or_calls_profile(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                patch.object(SocialState, '_call', new=AsyncMock()) as update, \
                patch('Codeboxd_main.state.social.rx.get_upload_dir', return_value=Path(directory)):
            await self.state.stage_profile_banner([self.image])
            self.assertEqual(list(Path(directory).rglob('*')), [])
        update.assert_not_awaited()
        self.assertEqual(self.state._profile_banner_content, b'\x89PNG\r\n\x1a\nimage-bytes')
        self.assertEqual(self.state.profile_banner_mime, 'image/png')
        self.assertEqual(self.state.profile['banner_url'], 'https://old.example/banner.png')

    def test_banner_display_recovers_existing_file_from_previous_local_port(self):
        stored = 'http://localhost:8000/_upload/profiles/1/banner-abc.png'
        self.state.profile = {**self.state.profile, 'banner_url': stored}
        config = SimpleNamespace(api_url='http://localhost:8030', prepend_backend_path=lambda path: '/api'+path)
        with tempfile.TemporaryDirectory() as directory, \
                patch('Codeboxd_main.state.social.rx.get_upload_dir', return_value=Path(directory)), \
                patch('reflex_base.config.get_config', return_value=config):
            banner = Path(directory) / 'profiles/1/banner-abc.png'
            banner.parent.mkdir(parents=True)
            banner.write_bytes(b'banner')
            self.assertEqual(self.state.profile_banner_src,
                             'http://localhost:8030/api/_upload/profiles/1/banner-abc.png')
            self.assertEqual(self.state.profile['banner_url'], stored)
            self.state.profile = {**self.state.profile, 'user_id': '2'}
            self.assertEqual(self.state.profile_banner_src, '')
            self.state.profile = {**self.state.profile, 'banner_url': 'https://cdn.example/banner.png'}
            self.assertEqual(self.state.profile_banner_src, 'https://cdn.example/banner.png')

    async def test_rejected_banner_keeps_previous_image_and_local_files(self):
        self.state._profile_banner_content = b'\x89PNG\r\n\x1a\nimage-bytes'
        self.state.profile_banner_mime = 'image/png'
        uploaded = SimpleNamespace(secure_url='https://res.cloudinary.com/demo/image/upload/v1/codeboxd/banners/u1/'
                                   + 'a' * 32 + '.png')
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                patch('Codeboxd_main.state.social.upload_profile_banner_image', new=AsyncMock(return_value=uploaded)), \
                patch.object(SocialState, '_call', new=AsyncMock(side_effect=APIError('Rejected', 422))), \
                patch('Codeboxd_main.state.social.rx.get_upload_dir', return_value=Path(directory)):
            previous = Path(directory) / 'previous.png'
            previous.write_bytes(b'previous-image')
            await self.state.save_profile({'username': 'member', 'display_name': 'Member', 'bio': ''})
            self.assertEqual(list(Path(directory).rglob('*.png')), [previous])
            self.assertEqual(previous.read_bytes(), b'previous-image')
            self.assertEqual(self.state.profile['banner_url'], 'https://old.example/banner.png')

    async def test_other_profile_owner_cannot_write_banner(self):
        self.state.profile['user_id'] = '2'
        with patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                patch.object(SocialState, '_call', new=AsyncMock()) as update:
            await self.state.stage_profile_banner([self.image])
        self.image.read.assert_not_awaited()
        update.assert_not_awaited()
