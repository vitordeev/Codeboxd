"""Banner de perfil persistido: adaptador Cloudinary, estado do editor e contratos Xano."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import reflex as rx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.services.cloudinary_uploads import MAX_BYTES, upload_profile_banner_image
from Codeboxd_main.state.social import SocialState

ROOT = Path(__file__).resolve().parents[1]
ENV = {'CLOUDINARY_CLOUD_NAME': 'demo-test', 'CLOUDINARY_API_KEY': 'dummy-key',
       'CLOUDINARY_API_SECRET': 'dummy-secret'}
FLAG = {'CLOUDINARY_PROFILE_IMAGES_ENABLED': 'true'}
PNG = b'\x89PNG\r\n\x1a\n' + b'fictional-banner'
PUBLIC_ID = 'codeboxd/banners/u7/' + 'a' * 32
REAL_ASYNC_CLIENT = httpx.AsyncClient


def receipt_body():
    return {'secure_url': f'https://res.cloudinary.com/demo-test/image/upload/v1/{PUBLIC_ID}.png',
            'public_id': PUBLIC_ID, 'asset_id': 'fixture-asset', 'resource_type': 'image', 'type': 'upload',
            'width': 1500, 'height': 500, 'bytes': 100, 'format': 'png', 'version': 1,
            'signature': hashlib.sha1(f'public_id={PUBLIC_ID}&version=1dummy-secret'.encode()).hexdigest()}


class ProfileBannerAdapterTests(unittest.IsolatedAsyncioTestCase):
    async def upload(self, handler, env, **kwargs):
        client = REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler))
        with patch.dict(os.environ, env, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient', return_value=client), \
             patch('Codeboxd_main.services.cloudinary_uploads.time.time', return_value=1700000000), \
             patch('Codeboxd_main.services.cloudinary_uploads.uuid.uuid4', return_value=SimpleNamespace(hex='a' * 32)):
            return await upload_profile_banner_image(**({'owner_id': 7, 'content': PNG, 'mime': 'image/png'} | kwargs))

    async def test_banner_uses_own_namespace_and_verified_signed_receipt(self):
        requests = []

        def handler(request):
            requests.append(request)
            self.assertIn(PUBLIC_ID.encode(), request.content)
            self.assertNotIn(b'dummy-secret', request.content)
            return httpx.Response(200, json=receipt_body())

        uploaded = await self.upload(handler, ENV | FLAG)
        self.assertEqual(uploaded.public_id, PUBLIC_ID)
        self.assertEqual(uploaded.secure_url, receipt_body()['secure_url'])
        self.assertEqual(len(requests), 1)

    async def test_accepts_png_jpg_webp_and_gif(self):
        for content, mime in ((PNG, 'image/png'), (b'\xff\xd8\xff' + b'x', 'image/jpeg'),
                              (b'RIFF1234WEBPxx', 'image/webp'), (b'GIF89a' + b'x', 'image/gif')):
            with patch('Codeboxd_main.services.cloudinary_uploads._upload_managed_image',
                       new=AsyncMock(return_value='ok')) as managed, patch.dict(os.environ, ENV | FLAG, clear=True):
                self.assertEqual(await upload_profile_banner_image(owner_id=7, content=content, mime=mime), 'ok')
            self.assertEqual(managed.await_args.kwargs['flag'], 'CLOUDINARY_PROFILE_IMAGES_ENABLED')
            self.assertTrue(managed.await_args.kwargs['public_id'].startswith('codeboxd/banners/u7/'))

    async def test_flag_must_be_exactly_true_and_never_calls_network(self):
        for flag in ({}, {'CLOUDINARY_PROFILE_IMAGES_ENABLED': 'false'}, {'CLOUDINARY_PROFILE_IMAGES_ENABLED': '1'},
                     {'CLOUDINARY_PROFILE_IMAGES_ENABLED': 'yes'}):
            with patch.dict(os.environ, ENV | flag, clear=True), \
                 patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient') as client:
                with self.assertRaises(APIError):
                    await upload_profile_banner_image(owner_id=7, content=PNG, mime='image/png')
                client.assert_not_called()

    async def test_invalid_owner_size_and_type_rejected_before_network(self):
        for kwargs in ({'owner_id': 0}, {'owner_id': True}, {'content': b''},
                       {'content': b'\x89PNG\r\n\x1a\n' + b'x' * MAX_BYTES},
                       {'content': b'<svg/>', 'mime': 'image/svg+xml'}, {'content': b'not a png'},
                       {'content': b'RIFF1234AVIx', 'mime': 'image/webp'}):
            with patch.dict(os.environ, ENV | FLAG, clear=True), \
                 patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient') as client:
                with self.assertRaises(APIError):
                    await upload_profile_banner_image(**({'owner_id': 7, 'content': PNG, 'mime': 'image/png'} | kwargs))
                client.assert_not_called()

    async def test_provider_failure_is_sanitized_and_not_retried(self):
        for status in (400, 401, 413, 429, 500):
            requests = []

            def handler(request):
                requests.append(request)
                return httpx.Response(status, json={'error': 'dummy-secret internal detail'})

            with self.assertRaises(APIError) as failure:
                await self.upload(handler, ENV | FLAG)
            self.assertNotIn('dummy-secret', str(failure.exception))
            self.assertEqual(len(requests), 1)

    async def test_forged_receipt_for_other_namespace_is_rejected(self):
        body = receipt_body() | {'secure_url': receipt_body()['secure_url'].replace('banners', 'avatars')}
        with self.assertRaises(APIError):
            await self.upload(lambda request: httpx.Response(200, json=body), ENV | FLAG)


class ProfileBannerStateTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.state = rx.State(_reflex_internal_init=True).get_substate(SocialState.get_full_name().split('.'))
        self.state.user_id = 7
        self.state.session_token = 'fixture-session'
        self.state.profile = {'user_id': '7', 'username': 'viewer', 'display_name': 'Viewer', 'bio': '',
                              'avatar_url': '', 'banner_url': 'https://old.example/banner.png'}
        self.uploaded = SimpleNamespace(secure_url=receipt_body()['secure_url'])
        self.form = {'username': 'viewer', 'display_name': 'Viewer', 'bio': ''}

    def file(self, content=PNG, name='meu-banner.png'):
        return SimpleNamespace(read=AsyncMock(return_value=content), name=name)

    async def stage(self, *files):
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
             patch('Codeboxd_main.state.social.rx.get_upload_dir', return_value=Path(directory)):
            await self.state.stage_profile_banner(list(files))
            self.assertEqual(list(Path(directory).rglob('*')), [])

    async def save(self, upload=None, call=None):
        upload = upload or AsyncMock(return_value=self.uploaded)
        call = call or AsyncMock(side_effect=lambda method, path, data: {'user_id': 7, **data})
        with patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)), \
             patch('Codeboxd_main.state.social.upload_profile_banner_image', new=upload), \
             patch.object(SocialState, '_call', new=call):
            await self.state.save_profile(self.form)
        return upload, call

    async def test_staging_shows_preview_name_without_uploading(self):
        upload = AsyncMock()
        with patch('Codeboxd_main.state.social.upload_profile_banner_image', new=upload):
            await self.stage(self.file())
        upload.assert_not_awaited()
        self.assertEqual(self.state.profile_banner_filename, 'meu-banner.png')
        self.assertEqual(self.state.profile_banner_mime, 'image/png')
        self.assertEqual(self.state.notice, '')  # carregamento-fotos-perfil: sem aviso citando o provedor
        self.assertFalse(self.state.profile_banner_staging)

    async def test_invalid_type_or_size_is_not_staged(self):
        for content in (b'<svg/>', b'', b'\x89PNG\r\n\x1a\n' + b'x' * (5 * 1024 * 1024)):
            await self.stage(self.file(content))
            self.assertEqual(self.state.profile_banner_filename, '')
            self.assertEqual(self.state._profile_banner_content, b'')

    async def test_save_uploads_staged_banner_and_persists_cloudinary_url(self):
        await self.stage(self.file())
        upload, call = await self.save()
        upload.assert_awaited_once()
        self.assertEqual(upload.await_args.kwargs, {'owner_id': 7, 'content': PNG, 'mime': 'image/png'})
        self.assertEqual(call.await_args.args[2]['banner_url'], self.uploaded.secure_url)
        self.assertEqual(self.state.profile['banner_url'], self.uploaded.secure_url)
        self.assertEqual(self.state.profile_banner_filename, '')
        self.assertEqual(self.state._profile_banner_content, b'')

    async def test_failed_save_keeps_old_banner_and_reuses_upload_on_retry(self):
        await self.stage(self.file())
        upload, _ = await self.save(call=AsyncMock(side_effect=APIError('simulated failure', 503)))
        self.assertEqual(self.state.profile['banner_url'], 'https://old.example/banner.png')
        self.assertEqual(self.state._profile_banner_uploaded_url, self.uploaded.secure_url)
        retry, call = await self.save()
        retry.assert_not_awaited()
        self.assertEqual(call.await_args.args[2]['banner_url'], self.uploaded.secure_url)

    async def test_provider_failure_keeps_profile_unchanged(self):
        await self.stage(self.file())
        call = AsyncMock()
        await self.save(upload=AsyncMock(side_effect=APIError('O serviço de imagens não aceitou o envio.')), call=call)
        call.assert_not_awaited()
        self.assertEqual(self.state.profile['banner_url'], 'https://old.example/banner.png')
        self.assertEqual(self.state.profile_banner_filename, 'meu-banner.png')

    async def test_session_change_during_upload_does_not_save(self):
        await self.stage(self.file())

        async def switch_session(**kwargs):
            self.state.session_token = 'other-session'
            return self.uploaded

        _, call = await self.save(upload=AsyncMock(side_effect=switch_session))
        call.assert_not_awaited()
        self.assertEqual(self.state.profile['banner_url'], 'https://old.example/banner.png')

    async def test_removal_request_saves_empty_banner_and_can_be_cancelled(self):
        self.state.request_profile_banner_removal()
        self.assertTrue(self.state.profile_banner_remove_requested)
        self.state.request_profile_banner_removal()
        self.assertFalse(self.state.profile_banner_remove_requested)
        self.state.request_profile_banner_removal()
        upload, call = await self.save()
        upload.assert_not_awaited()
        self.assertEqual(call.await_args.args[2]['banner_url'], '')
        self.assertEqual(self.state.profile['banner_url'], '')
        self.assertFalse(self.state.profile_banner_remove_requested)
        self.assertEqual(self.state.profile_banner_src, '')

    async def test_staging_cancels_removal_and_selection_can_be_discarded(self):
        self.state.request_profile_banner_removal()
        await self.stage(self.file())
        self.assertFalse(self.state.profile_banner_remove_requested)
        self.state.remove_staged_profile_banner()
        self.assertEqual(self.state.profile_banner_filename, '')
        self.assertEqual(self.state._profile_banner_content, b'')
        _, call = await self.save()
        self.assertEqual(call.await_args.args[2]['banner_url'], 'https://old.example/banner.png')

    def test_visitor_cannot_request_removal(self):
        self.state.profile = {**self.state.profile, 'user_id': '8'}
        self.state.request_profile_banner_removal()
        self.assertFalse(self.state.profile_banner_remove_requested)

    def test_persisted_cloudinary_banner_is_displayed(self):
        self.state.profile = {**self.state.profile, 'banner_url': self.uploaded.secure_url}
        self.assertEqual(self.state.profile_banner_src, self.uploaded.secure_url)


class ProfileBannerContractTests(unittest.TestCase):
    def source(self, name):
        return (ROOT / 'xano' / name).read_text(encoding='utf-8')

    def test_table_put_and_get_carry_banner_url(self):
        self.assertIn('text banner_url? filters=trim|max:500', self.source('table/profile.xs'))
        put = self.source('api/codeboxd/profile_PUT.xs')
        self.assertIn('text banner_url? filters=trim|max:500', put)
        self.assertIn('banner_url: $input.banner_url', put)
        get = self.source('api/codeboxd/profiles_user_id_GET.xs')
        profile_query = get.split('} as $profile', 1)[0]
        # Sem "output": a linha completa do perfil, com banner_url, é devolvida.
        self.assertNotIn('output', profile_query)
        self.assertIn('response = {profile: $profile', get)

    @unittest.skipUnless(shutil.which('node'), 'node indisponível')
    def test_put_lambda_accepts_only_owner_cloudinary_banner_or_unchanged_value(self):
        code = json.loads(re.search(r'code = ("(?:[^"\\]|\\.)*")',
                                    self.source('api/codeboxd/profile_PUT.xs')).group(1))
        base = 'https://res.cloudinary.com/demo-test/image/upload/v3/codeboxd/'
        legacy = 'http://localhost:8000/_upload/profiles/7/banner-abc.png'
        cases = [
            ({'banner_url': base + 'banners/u7/' + 'b' * 32 + '.webp'}, True),
            ({'banner_url': ''}, True),
            ({'banner_url': legacy}, True),
            ({'banner_url': base + 'banners/u8/' + 'b' * 32 + '.png'}, False),
            ({'banner_url': base + 'avatars/u7/' + 'b' * 32 + '.png'}, False),
            ({'banner_url': 'https://evil.example/banner.png'}, False),
            ({'banner_url': base + 'banners/u7/' + 'b' * 32 + '.png?x=1'}, False),
            ({'avatar_url': base + 'banners/u7/' + 'b' * 32 + '.png'}, False),
            ({'avatar_url': base + 'avatars/u7/' + 'b' * 32 + '.png'}, True),
        ]
        script = ('const code = process.argv[1]; const cases = JSON.parse(process.argv[2]);'
                  'const f = new Function("$input", "$var", "$env", "$auth", code);'
                  'console.log(JSON.stringify(cases.map(i => f({username: "viewer", ...i},'
                  '{current_profile: {avatar_url: "", banner_url: "' + legacy + '"}},'
                  '{CLOUDINARY_CLOUD_NAME: "demo-test"}, {id: 7}))));')
        output = subprocess.run(['node', '-e', script, code, json.dumps([c for c, _ in cases])],
                                capture_output=True, text=True, timeout=30, check=True).stdout
        self.assertEqual(json.loads(output), [expected for _, expected in cases])


if __name__ == '__main__':
    unittest.main()
