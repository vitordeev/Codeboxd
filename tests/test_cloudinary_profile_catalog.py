from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.state.social import SocialState
from Codeboxd_main.state.admin import AdminState
from Codeboxd_main.services.api import APIError


async def finish(event):
    async for _ in event:
        pass


class CloudinaryProfileCatalogStateTests(unittest.IsolatedAsyncioTestCase):
    async def test_profile_save_persists_uploaded_cloudinary_url_and_keeps_old_url_on_failure(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'avatar.png'
            path.write_bytes(b'fixture-image')
            state = rx.State(_reflex_internal_init=True).get_substate(SocialState.get_full_name().split('.'))
            state.user_id = 7
            state.session_token = 'fixture-session'
            state.profile = {'user_id': '7', 'username': 'viewer', 'display_name': 'Viewer',
                'bio': '', 'avatar_url': 'https://old.example/avatar.png', 'banner_url': ''}
            state._profile_avatar_path = str(path)
            state.profile_avatar_mime = 'image/png'
            uploaded = SimpleNamespace(secure_url='https://res.cloudinary.com/demo/image/upload/v1/avatar.png')
            call = AsyncMock(return_value=state.profile | {'avatar_url': uploaded.secure_url})
            with patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                 patch('Codeboxd_main.state.social.upload_profile_image', new=AsyncMock(return_value=uploaded)), \
                 patch.object(SocialState, '_call', new=call):
                await state.save_profile({'username': 'viewer', 'display_name': 'Viewer', 'bio': ''})
            self.assertEqual(call.await_args.args[2]['avatar_url'], uploaded.secure_url)
            self.assertEqual(state.profile['avatar_url'], uploaded.secure_url)
            self.assertFalse(path.exists())

            state._profile_avatar_path = str(path)
            path.write_bytes(b'fixture-image')
            state.profile_avatar_mime = 'image/png'
            state._profile_avatar_uploaded_url = uploaded.secure_url
            failing_call = AsyncMock(side_effect=APIError('simulated save failure', 503))
            with patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
                 patch.object(SocialState, '_call', new=failing_call):
                await state.save_profile({'username': 'viewer', 'display_name': 'Viewer', 'bio': ''})
            failing_call.assert_awaited_once()
            self.assertEqual(state.profile['avatar_url'], uploaded.secure_url)

    async def test_manual_create_and_edit_send_cloudinary_cover_url(self):
        url = 'https://res.cloudinary.com/demo/image/upload/v1/manual-cover.png'
        state = rx.State(_reflex_internal_init=True).get_substate(AdminState.get_full_name().split('.'))
        state.user_id = 9
        state.user_role = 'admin'
        state.session_token = 'admin-session'
        state.catalog_type = 'movie'
        state._catalog_cover_path = 'staged-cover.png'
        state._catalog_cover_mode = 'create'
        state._catalog_cover_mime = 'image/png'
        with patch.object(AdminState, '_require_admin', new=AsyncMock(return_value=True)), \
             patch.object(AdminState, '_catalog_cover_cloudinary_url', new=AsyncMock(return_value=url)), \
             patch('Codeboxd_main.state.admin.request', new=AsyncMock(return_value={
                 'created': True, 'item': {'id': 1}})) as request, \
             patch.object(AdminState, '_fetch_catalog', new=AsyncMock()):
            await finish(state.create_catalog_item({'external_source': 'manual', 'title': 'Fixture',
                'description': '', 'year': ''}))
        self.assertEqual(request.await_args.kwargs['data']['cover_url'], url)

        state.catalog_edit_id = '1'
        state.catalog_edit_title = 'Fixture'
        state.catalog_edit_description = ''
        state.catalog_edit_cover = 'https://old.example/cover.jpg'
        state.catalog_edit_year = ''
        state.catalog_edit_manual = True
        state._catalog_cover_path = 'staged-cover.png'
        state._catalog_cover_mode = 'edit'
        with patch.object(AdminState, '_require_admin', new=AsyncMock(return_value=True)), \
             patch.object(AdminState, '_catalog_cover_cloudinary_url', new=AsyncMock(return_value=url)), \
             patch('Codeboxd_main.state.admin.request', new=AsyncMock(return_value={'id': 1})) as request, \
             patch.object(AdminState, '_fetch_catalog', new=AsyncMock()):
            await finish(state.save_catalog_edit())
        self.assertEqual(request.await_args.kwargs['data']['cover_url'], url)
