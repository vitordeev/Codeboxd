"""Prepared upload transport contracts; no network or real Cloudinary account."""
import hashlib
import os
from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import httpx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.services.cloudinary_uploads import (upload_post_image, upload_config, post_image_payload,
    _read_image, destroy_cleanup_candidate, MAX_BYTES, upload_profile_image, upload_manual_cover,
    CloudinaryImage, managed_upload_config)

ENV = {'CLOUDINARY_UPLOADS_ENABLED': 'true', 'CLOUDINARY_CLOUD_NAME': 'demo-test',
       'CLOUDINARY_API_KEY': 'dummy-key', 'CLOUDINARY_API_SECRET': 'dummy-secret'}
PUBLIC_ID = 'codeboxd/posts/u7/fixed-id'
PNG = b'\x89PNG\r\n\x1a\n' + b'fictional-image'
REAL_ASYNC_CLIENT = httpx.AsyncClient


def image():
    return {'secure_url': 'https://res.cloudinary.com/demo-test/image/upload/v1/' + PUBLIC_ID + '.png',
            'public_id': PUBLIC_ID, 'asset_id': 'test-asset', 'resource_type': 'image', 'type': 'upload',
            'width': 40, 'height': 30, 'bytes': 100, 'format': 'png', 'api_key': 'provider-extra-field',
            'version': 1, 'signature': hashlib.sha1((f'public_id={PUBLIC_ID}&version=1dummy-secret').encode()).hexdigest()}


class CloudinaryUploadTests(unittest.IsolatedAsyncioTestCase):
    async def test_profile_and_manual_cover_uploads_use_separate_owner_scoped_namespaces(self):
        receipt = CloudinaryImage('https://res.cloudinary.com/demo-test/image/upload/v1/x.png',
            'x', 'asset', 1, 1, 10, 'png', 1, 'signature')
        with patch.dict(os.environ, ENV | {'CLOUDINARY_PROFILE_IMAGES_ENABLED': 'true',
                                           'CLOUDINARY_MANUAL_COVERS_ENABLED': 'true'}, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.uuid.uuid4', return_value=SimpleNamespace(hex='a'*32)), \
             patch('Codeboxd_main.services.cloudinary_uploads._upload_managed_image', return_value=receipt) as upload:
            self.assertEqual(await upload_profile_image(owner_id=7, content=PNG, mime='image/png'), receipt)
            self.assertEqual(await upload_manual_cover(admin_id=9, content=PNG, mime='image/png'), receipt)
        self.assertEqual(upload.call_args_list[0].kwargs['public_id'], 'codeboxd/avatars/u7/'+'a'*32)
        self.assertEqual(upload.call_args_list[0].kwargs['flag'], 'CLOUDINARY_PROFILE_IMAGES_ENABLED')
        self.assertEqual(upload.call_args_list[1].kwargs['public_id'], 'codeboxd/manual-covers/u9/'+'a'*32)
        self.assertEqual(upload.call_args_list[1].kwargs['flag'], 'CLOUDINARY_MANUAL_COVERS_ENABLED')

    async def test_managed_upload_flags_default_off_and_reject_unknown_flag(self):
        for flag in ('CLOUDINARY_PROFILE_IMAGES_ENABLED', 'CLOUDINARY_MANUAL_COVERS_ENABLED', 'OTHER_FLAG'):
            with patch.dict(os.environ, ENV, clear=True):
                with self.assertRaises(APIError):
                    managed_upload_config(flag)

    async def test_profile_managed_upload_is_signed_and_verifies_cloudinary_url(self):
        public_id = 'codeboxd/avatars/u7/' + 'a'*32
        body = {'secure_url': f'https://res.cloudinary.com/demo-test/image/upload/v1/{public_id}.png',
            'public_id': public_id, 'asset_id': 'fixture-asset', 'resource_type': 'image', 'type': 'upload',
            'width': 40, 'height': 30, 'bytes': 100, 'format': 'png', 'version': 1,
            'signature': hashlib.sha1((f'public_id={public_id}&version=1dummy-secret').encode()).hexdigest()}
        def handler(request):
            self.assertEqual(str(request.url), 'https://api.cloudinary.com/v1_1/demo-test/image/upload')
            self.assertIn(public_id.encode(), request.content)
            self.assertIn(b'dummy-key', request.content)
            self.assertNotIn(b'dummy-secret', request.content)
            return httpx.Response(200, json=body)
        client = REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler))
        with patch.dict(os.environ, ENV | {'CLOUDINARY_PROFILE_IMAGES_ENABLED': 'true'}, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient', return_value=client), \
             patch('Codeboxd_main.services.cloudinary_uploads.time.time', return_value=1700000000), \
             patch('Codeboxd_main.services.cloudinary_uploads.uuid.uuid4', return_value=SimpleNamespace(hex='a'*32)):
            uploaded = await upload_profile_image(owner_id=7, content=PNG, mime='image/png')
        self.assertEqual(uploaded.secure_url, body['secure_url'])
        self.assertEqual(uploaded.public_id, public_id)

    async def send(self, handler, **kwargs):
        client = REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler))
        with patch.dict(os.environ, ENV, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient', return_value=client), \
             patch('Codeboxd_main.services.cloudinary_uploads.time.time', return_value=1700000000), \
             patch('Codeboxd_main.services.cloudinary_uploads.uuid.uuid4', return_value=SimpleNamespace(hex='fixed-id')):
            return await upload_post_image(**({'owner_id': 7, 'content': PNG, 'mime': 'image/png'} | kwargs))

    async def test_signed_upload_keeps_secret_private_and_returns_only_asset_metadata(self):
        def handler(request):
            self.assertEqual(str(request.url), 'https://api.cloudinary.com/v1_1/demo-test/image/upload')
            expected = hashlib.sha256(('overwrite=false&public_id=' + PUBLIC_ID + '&timestamp=1700000000dummy-secret').encode()).hexdigest()
            self.assertIn(expected.encode(), request.content)
            self.assertNotIn(b'dummy-secret', request.content)
            self.assertIn(b'dummy-key', request.content)
            self.assertIn(b'name="file"; filename="image.png"', request.content)
            self.assertIn(PNG, request.content)
            return httpx.Response(200, json=image())
        result = await self.send(handler)
        self.assertEqual(result.public_id, PUBLIC_ID)
        self.assertNotIn('provider-extra-field', repr(result))

    async def test_disabled_and_incomplete_configuration_never_call_network(self):
        for env in ({}, {**ENV, 'CLOUDINARY_UPLOADS_ENABLED': 'false'}, {**ENV, 'CLOUDINARY_API_SECRET': ''},
                    {**ENV, 'CLOUDINARY_CLOUD_NAME': 'bad/host'}):
            with patch.dict(os.environ, env, clear=True), patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient') as client:
                with self.assertRaises(APIError):
                    await upload_post_image(owner_id=7, content=PNG, mime='image/png')
                client.assert_not_called()

    async def test_invalid_owner_size_and_format_rejected_before_network(self):
        for kwargs in ({'owner_id': 0}, {'owner_id': True}, {'content': b''}, {'content': b'x' * (MAX_BYTES + 1)},
                       {'content': b'<svg>image</svg>', 'mime': 'image/svg+xml'}, {'content': b'not a png'},
                       {'content': b'RIFFbad', 'mime': 'image/webp'}):
            with patch.dict(os.environ, ENV, clear=True), patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient') as client:
                with self.assertRaises(APIError):
                    await upload_post_image(**({'owner_id': 7, 'content': PNG, 'mime': 'image/png'} | kwargs))
                client.assert_not_called()

    async def test_provider_errors_are_sanitized_and_not_retried(self):
        for status in (301, 400, 401, 403, 413, 429, 500):
            requests = []
            def handler(request):
                requests.append(request)
                return httpx.Response(status, json={'error': 'dummy-secret internal detail'})
            with self.assertRaises(APIError) as failure:
                await self.send(handler)
            self.assertNotIn('dummy-secret', str(failure.exception))
            self.assertEqual(len(requests), 1)

    async def test_untrusted_or_incomplete_success_response_is_rejected(self):
        for changes in ({'secure_url': 'http://res.cloudinary.com/demo-test/image.png'},
                        {'secure_url': 'https://evil.example/image.png'},
                        {'secure_url': 'https://res.cloudinary.com/other-cloud/image.png'},
                        {'public_id': 'someone-elses-asset'}, {'width': True}, {'bytes': MAX_BYTES + 1},
                        {'resource_type': 'video'}, {'asset_id': ''}):
            with self.assertRaises(APIError):
                await self.send(lambda request: httpx.Response(200, json=image() | changes))

    async def test_network_and_invalid_json_do_not_expose_provider_details(self):
        def failed(request):
            raise httpx.ReadTimeout('internal-secret', request=request)
        for handler in (failed, lambda request: httpx.Response(200, text='internal-secret')):
            with self.assertRaises(APIError) as failure:
                await self.send(handler)
            self.assertNotIn('internal-secret', str(failure.exception))

    def test_configuration_repr_does_not_expose_credentials(self):
        with patch.dict(os.environ, ENV, clear=True):
            self.assertNotIn('dummy-secret', repr(upload_config()))
            self.assertNotIn('dummy-key', repr(upload_config()))

    async def test_valid_domain_url_for_different_asset_or_version_is_rejected(self):
        for url in (f'https://res.cloudinary.com/demo-test/image/upload/v1/other.png',
                    f'https://res.cloudinary.com/demo-test/image/upload/v2/{PUBLIC_ID}.png',
                    f'https://res.cloudinary.com/demo-test/image/upload/v1/{PUBLIC_ID}.jpg',
                    f'https://res.cloudinary.com/demo-test/image/upload/c_scale,w_1/v1/{PUBLIC_ID}.png'):
            with self.subTest(url=url), self.assertRaises(APIError):
                await self.send(lambda request: httpx.Response(200, json=image() | {'secure_url': url}))

    async def test_missing_forged_or_malformed_receipt_is_rejected(self):
        for changes in ({'version': None}, {'version': True}, {'version': 0}, {'version': 2},
                        {'signature': None}, {'signature': '0'*40}, {'signature': 'á'*40},
                        {'signature': ''}):
            with self.subTest(changes=changes), self.assertRaises(APIError):
                await self.send(lambda request: httpx.Response(200, json=image() | changes))

    async def test_sha256_response_receipt_is_also_accepted(self):
        signature = hashlib.sha256((f'public_id={PUBLIC_ID}&version=1dummy-secret').encode()).hexdigest()
        result = await self.send(lambda request: httpx.Response(200, json=image() | {'signature': signature}))
        self.assertEqual(result.version, 1)
        self.assertNotIn(signature, repr(result))

    def owned_image(self):
        public_id = 'codeboxd/posts/u7/' + 'a'*32
        body = image() | {'public_id': public_id,
            'secure_url': f'https://res.cloudinary.com/demo-test/image/upload/v1/{public_id}.png',
            'signature': hashlib.sha1((f'public_id={public_id}&version=1dummy-secret').encode()).hexdigest()}
        return _read_image(body, upload_config(), public_id)

    def test_payload_is_bound_to_owner_without_accepting_arbitrary_metadata(self):
        with patch.dict(os.environ, ENV, clear=True):
            uploaded = self.owned_image()
            payload = post_image_payload(uploaded, owner_id=7)
            self.assertEqual(set(payload), {'image_provider', 'image_public_id', 'image_version', 'image_signature'})
            self.assertNotIn('asset_id', str(payload))
            self.assertNotIn('dummy-secret', str(payload))
            for owner in (True, 0, 8):
                with self.subTest(owner=owner), self.assertRaises(APIError):
                    post_image_payload(uploaded, owner_id=owner)

    def test_payload_rechecks_tampered_object_and_current_configuration(self):
        with patch.dict(os.environ, ENV, clear=True):
            uploaded = self.owned_image()
            for altered in (replace(uploaded, signature='0'*40), replace(uploaded, version=2),
                            replace(uploaded, public_id=uploaded.public_id + '/child'),
                            replace(uploaded, secure_url='https://res.cloudinary.com/demo-test/foreign.png')):
                with self.subTest(altered=repr(altered)), self.assertRaises(APIError):
                    post_image_payload(altered, owner_id=7)
            with patch.dict(os.environ, {'CLOUDINARY_UPLOADS_ENABLED': 'false'}), self.assertRaises(APIError):
                post_image_payload(uploaded, owner_id=7)

    async def test_cleanup_checks_exact_cloudinary_resource_then_destroys_once(self):
        public_id = 'codeboxd/posts/u7/' + 'a'*32
        resource = image() | {'public_id': public_id,
            'secure_url': f'https://res.cloudinary.com/demo-test/image/upload/v1/{public_id}.png'}
        candidate = {'owner_id': 7, 'cloud': 'demo-test', 'public_id': public_id,
            'asset_id': 'test-asset', 'version': 1, 'format': 'png', 'bytes': 100,
            'width': 40, 'height': 30}
        calls = []
        def handler(request):
            calls.append(request)
            if request.method == 'GET':
                return httpx.Response(200, json=resource)
            self.assertEqual(request.url.path, '/v1_1/demo-test/image/destroy')
            self.assertIn(b'public_id=codeboxd%2Fposts%2Fu7%2F' + b'a'*32, request.content)
            self.assertNotIn(b'dummy-secret', request.content)
            return httpx.Response(200, json={'result': 'ok'})
        def client_factory(**kwargs):
            return REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler), **kwargs)
        with patch.dict(os.environ, ENV, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient', side_effect=client_factory), \
             patch('Codeboxd_main.services.cloudinary_uploads.time.time', return_value=1700000000):
            self.assertEqual(await destroy_cleanup_candidate(candidate), 'deleted')
        self.assertEqual([call.method for call in calls], ['GET', 'POST'])

    async def test_cleanup_metadata_mismatch_never_calls_destroy(self):
        public_id = 'codeboxd/posts/u7/' + 'a'*32
        resource = image() | {'public_id': public_id, 'asset_id': 'changed-asset',
            'secure_url': f'https://res.cloudinary.com/demo-test/image/upload/v1/{public_id}.png'}
        candidate = {'owner_id': 7, 'cloud': 'demo-test', 'public_id': public_id,
            'asset_id': 'test-asset', 'version': 1, 'format': 'png', 'bytes': 100,
            'width': 40, 'height': 30}
        calls = []
        def handler(request):
            calls.append(request)
            return httpx.Response(200, json=resource)
        def client_factory(**kwargs):
            return REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler), **kwargs)
        with patch.dict(os.environ, ENV, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient', side_effect=client_factory):
            with self.assertRaises(APIError):
                await destroy_cleanup_candidate(candidate)
        self.assertEqual([call.method for call in calls], ['GET'])

    async def test_reconciliation_cleanup_marks_missing_provider_asset_absent_without_destroy(self):
        public_id = 'codeboxd/posts/u7/' + 'a'*32
        calls = []
        def handler(request):
            calls.append(request)
            return httpx.Response(404, json={'error': {'message': 'not found'}})
        def client_factory(**kwargs):
            return REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler), **kwargs)
        candidate = {'owner_id': 7, 'cloud': 'demo-test', 'public_id': public_id,
            'asset_id': None, 'version': None, 'format': None, 'bytes': None,
            'width': None, 'height': None}
        with patch.dict(os.environ, ENV, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient', side_effect=client_factory):
            outcome = await destroy_cleanup_candidate(candidate)
        self.assertEqual(outcome, 'absent')
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].method, 'GET')
