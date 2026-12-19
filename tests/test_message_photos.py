"""Fotos nas mensagens privadas (enviar-fotos-mensagens, 18/12/2026).

Contratos Xano (fontes .xs e lambdas executados localmente no Node), adaptador
Cloudinary com transporte simulado e estado do compositor. Nada é publicado e
nenhum serviço real é chamado.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import httpx
import reflex as rx

from Codeboxd_main.services import messages as api
from Codeboxd_main.services.api import APIError
from Codeboxd_main.services.cloudinary_uploads import (
    CloudinaryImage, managed_upload_config, upload_message_image)
from Codeboxd_main.state.messages import MessagesState

ROOT = Path(__file__).resolve().parents[1]
XANO = ROOT / 'xano'
API = XANO / 'api' / 'codeboxd'
NODE = shutil.which('node')
VIEWER, OTHER = 7, 9
ENV = {'CLOUDINARY_CLOUD_NAME': 'demo-test', 'CLOUDINARY_API_KEY': 'dummy-key',
       'CLOUDINARY_API_SECRET': 'dummy-secret'}
FLAG_ON = {'CLOUDINARY_UPLOADS_ENABLED': 'true'}
PNG = b'\x89PNG\r\n\x1a\n' + b'fictional-photo'
JPG = b'\xff\xd8\xff' + b'fictional-photo'
HEX = 'a' * 32
PUBLIC_ID = f'codeboxd/messages/u{VIEWER}/{HEX}'
URL = f'https://res.cloudinary.com/demo-test/image/upload/v1/{PUBLIC_ID}.png'
REAL_ASYNC_CLIENT = httpx.AsyncClient


def source(name):
    return (API / name).read_text(encoding='utf-8')


def lambdas(name):
    return [json.loads(code) for code in re.findall(r'code = ("(?:[^"\\]|\\.)*")', source(name))]


def run_lambda(code, cases):
    """Executa como o Xano, com $env e $auth sintéticos."""
    script = ('const code = process.argv[1]; const cases = JSON.parse(process.argv[2]);'
              'const f = new Function("$input", "$var", "$env", "$auth", code);'
              'console.log(JSON.stringify(cases.map(c => f(c.input || {}, c.var || {}, c.env || {}, c.auth || {}))));')
    output = subprocess.run([NODE, '-e', script, code, json.dumps(cases)], capture_output=True, text=True,
                            timeout=30, check=True, encoding='utf-8').stdout
    return json.loads(output)


def receipt_body(public_id=PUBLIC_ID):
    return {'secure_url': f'https://res.cloudinary.com/demo-test/image/upload/v1/{public_id}.png',
            'public_id': public_id, 'asset_id': 'fixture-asset', 'resource_type': 'image', 'type': 'upload',
            'width': 800, 'height': 600, 'bytes': 100, 'format': 'png', 'version': 1,
            'signature': hashlib.sha1(f'public_id={public_id}&version=1dummy-secret'.encode()).hexdigest()}


def image(url=URL):
    return CloudinaryImage(url, PUBLIC_ID, 'fixture-asset', 800, 600, 100, 'png', 1, 'sig')


def row(mid, ts, sender=OTHER, body='', image_url=URL, **extra):
    return {'id': mid, 'conversation_id': 5, 'sender_id': sender, 'body': body, 'created_at': ts,
            'image_url': image_url, 'image_width': 800, 'image_height': 600, **extra}


def header(**changes):
    return {'id': 5, 'other_user_id': OTHER, 'other_status': 'active', 'other_display_name': 'Outra Pessoa',
            'other_username': 'outra', 'other_avatar_url': '', 'can_send': True, 'blocked_reason': '', **changes}


class FakeUpload:
    def __init__(self, content, name='foto.png'):
        self.content, self.name = content, name

    async def read(self, size=-1):
        return self.content if size < 0 else self.content[:size]


async def drain(result):
    events = []
    if hasattr(result, '__aiter__'):
        async for event in result:
            events.append(event)
    elif hasattr(result, '__await__'):
        events.append(await result)
    else:
        events.append(result)
    return [event for event in events if event is not None]


# --- Xano ----------------------------------------------------------------
class MessagePhotoXanoSourceTests(unittest.TestCase):
    def test_table_adds_optional_image_columns_and_keeps_guid(self):
        table = (XANO / 'table' / 'private_message.xs').read_text(encoding='utf-8')
        for column in ('text body? filters=max:2000', 'text image_url? filters=trim|max:500',
                       'int image_width?=0 filters=min:0', 'int image_height?=0 filters=min:0'):
            self.assertIn(column, table)
        self.assertIn('guid = "CBPrivateMessageTable20261218"', table)

    def test_send_accepts_optional_image_and_persists_and_returns_it(self):
        text = source('conversations_conversation_id_messages_POST.xs')
        self.assertIn('text body? filters=max:8000', text)
        self.assertIn('text image_url? filters=trim|max:500', text)
        self.assertIn('int image_width?=0 filters=min:0', text)
        self.assertIn('image_url: $normalized.image_url, image_width: $normalized.image_width', text)
        self.assertIn('image_url: $result.image_url, image_width: $result.image_width', text)
        self.assertIn('guid = "CBConversationSend20261218"', text)
        # A validação acontece antes da transação (nada é gravado com URL inválida).
        self.assertLess(text.index('precondition ($normalized != false)'), text.index('db.transaction'))

    def test_history_and_report_snapshot_return_the_image(self):
        self.assertIn('"body", "image_url", "image_width", "image_height", "created_at"',
                      source('conversations_conversation_id_messages_GET.xs'))
        report = source('reports_POST.xs')
        branch = report.split('if ($input.target_type == "message") {', 1)[1].split('if ($input.target_type == "post")', 1)[0]
        self.assertEqual(branch.count('"image_url"'), 2)
        self.assertIn("image_url: String(m.image_url || '').slice(0, 500)", branch)


@unittest.skipUnless(NODE, 'node indisponível')
class MessagePhotoXanoLambdaTests(unittest.TestCase):
    KEY = 'b' * 32

    def send(self, **inputs):
        code = lambdas('conversations_conversation_id_messages_POST.xs')[0]
        case = {'input': {'operation_key': self.KEY, **inputs}, 'env': {'CLOUDINARY_CLOUD_NAME': 'demo-test'},
                'auth': {'id': VIEWER}}
        return run_lambda(code, [case])[0]

    def test_photo_only_photo_with_caption_and_text_only(self):
        only = self.send(body='', image_url=URL, image_width=800, image_height=600)
        self.assertEqual(only, {'body': '', 'image_url': URL, 'image_width': 800, 'image_height': 600,
                                'preview': '\U0001F4F7 Foto'})
        caption = self.send(body='  olha\r\nisso ', image_url=URL)
        self.assertEqual((caption['body'], caption['preview']), ('olha\nisso', '\U0001F4F7 olha isso'))
        self.assertEqual((caption['image_width'], caption['image_height']), (0, 0))
        text = self.send(body='oi', image_width=800)
        self.assertEqual((text['image_url'], text['image_width'], text['preview']), ('', 0, 'oi'))

    def test_empty_message_and_long_caption_are_refused(self):
        self.assertFalse(self.send(body='   '))
        self.assertFalse(self.send(body='x' * 2001, image_url=URL))
        self.assertEqual(len(self.send(body='y' * 2000, image_url=URL)['preview']), 140)

    def test_image_outside_sender_namespace_is_refused(self):
        bad = [
            URL.replace(f'/u{VIEWER}/', f'/u{OTHER}/'),                  # outro dono
            URL.replace('/codeboxd/messages/', '/codeboxd/posts/'),        # outro namespace
            URL.replace('demo-test', 'other-cloud'),                       # outra conta Cloudinary
            URL.replace('https://', 'http://'),
            URL.replace('res.cloudinary.com', 'evil.example'),
            URL.replace('res.cloudinary.com', 'res.cloudinary.com:8443'),
            URL + '?x=1', URL + '#x', URL.replace('.png', '.svg'),
            URL.replace(HEX, 'A' * 32), URL.replace('/v1/', '/v0/'),
            URL.replace('https://', 'https://user:pw@'),
            URL.replace('/image/upload/', '/image/upload/../upload/'),
            'javascript:alert(1)', 'nota-url',
        ]
        for value in bad:
            with self.subTest(value=value):
                self.assertFalse(self.send(body='legenda', image_url=value))

    def test_idempotency_compares_text_and_image(self):
        code = lambdas('conversations_conversation_id_messages_POST.xs')[1]
        normalized = {'body': 'oi', 'image_url': URL}
        cases = [{'var': {'existing': {'body': 'oi', 'image_url': URL}, 'normalized': normalized}},
                 {'var': {'existing': {'body': 'oi', 'image_url': ''}, 'normalized': normalized}},
                 {'var': {'existing': {'body': 'outro', 'image_url': URL}, 'normalized': normalized}},
                 # Linha antiga sem coluna de imagem (null) repetida sem foto.
                 {'var': {'existing': {'body': 'oi', 'image_url': None}, 'normalized': {'body': 'oi', 'image_url': ''}}}]
        self.assertEqual(run_lambda(code, cases), [True, False, False, True])

    def test_report_snapshot_includes_image(self):
        code = lambdas('reports_POST.xs')[0]
        target = {'id': 20, 'conversation_id': 5, 'sender_id': 9, 'body': '', 'image_url': URL, 'created_at': 500}
        result = run_lambda(code, [{'var': {'target': target, 'previous_messages': [],
                                            'target_conversation': {'user_low_id': 7, 'user_high_id': 9}}}])[0]
        self.assertEqual(result['message']['image_url'], URL)


# --- Cloudinary ------------------------------------------------------------
class MessagePhotoUploadTests(unittest.IsolatedAsyncioTestCase):
    async def upload(self, handler, env, **kwargs):
        client = REAL_ASYNC_CLIENT(transport=httpx.MockTransport(handler))
        with patch.dict(os.environ, env, clear=True), \
             patch('Codeboxd_main.services.cloudinary_uploads.httpx.AsyncClient', return_value=client), \
             patch('Codeboxd_main.services.cloudinary_uploads.time.time', return_value=1700000000), \
             patch('Codeboxd_main.services.cloudinary_uploads.uuid.uuid4', return_value=SimpleNamespace(hex=HEX)):
            return await upload_message_image(**({'owner_id': VIEWER, 'content': PNG, 'mime': 'image/png'} | kwargs))

    async def test_uses_sender_namespace_and_verified_receipt(self):
        requests = []

        def handler(request):
            requests.append(request)
            self.assertIn(PUBLIC_ID.encode(), request.content)
            self.assertNotIn(b'dummy-secret', request.content)
            return httpx.Response(200, json=receipt_body())

        uploaded = await self.upload(handler, ENV | FLAG_ON)
        self.assertEqual((uploaded.public_id, uploaded.secure_url), (PUBLIC_ID, URL))
        self.assertEqual(len(requests), 1)

    async def test_flag_off_or_bad_bytes_never_reach_provider(self):
        def handler(request):
            raise AssertionError('não deveria chamar o provedor')
        for env, kwargs in ((ENV, {}), (ENV | {'CLOUDINARY_UPLOADS_ENABLED': 'false'}, {}),
                            (ENV | FLAG_ON, {'content': b'<svg/>', 'mime': 'image/png'}),
                            (ENV | FLAG_ON, {'content': PNG, 'mime': 'image/svg+xml'}),
                            (ENV | FLAG_ON, {'content': b'\x89PNG\r\n\x1a\n' + b'x' * (5 * 1024 * 1024)}),
                            (ENV | FLAG_ON, {'owner_id': 0})):
            with self.subTest(kwargs=list(kwargs)), self.assertRaises(APIError):
                await self.upload(handler, env, **kwargs)

    async def test_receipt_for_another_public_id_is_rejected(self):
        other = f'codeboxd/messages/u{OTHER}/{HEX}'
        with self.assertRaises(APIError):
            await self.upload(lambda request: httpx.Response(200, json=receipt_body(other)), ENV | FLAG_ON)

    def test_managed_config_accepts_posts_flag_only_when_on(self):
        with patch.dict(os.environ, ENV | FLAG_ON, clear=True):
            self.assertEqual(managed_upload_config('CLOUDINARY_UPLOADS_ENABLED').cloud_name, 'demo-test')
        with patch.dict(os.environ, ENV, clear=True), self.assertRaises(APIError):
            managed_upload_config('CLOUDINARY_UPLOADS_ENABLED')


# --- Serviço Reflex ----------------------------------------------------------
class MessagePhotoServiceTests(unittest.IsolatedAsyncioTestCase):
    def test_present_message_keeps_only_safe_image_urls(self):
        message = api.present_message(row(1, 10, body=None), VIEWER)
        self.assertEqual((message['body'], message['image_url'], message['image_ratio']), ('', URL, '800 / 600'))
        unsafe = api.present_message(row(1, 10, body='oi', image_url='https://evil.example/x.png'), VIEWER)
        self.assertEqual((unsafe['image_url'], unsafe['image_width'], unsafe['image_ratio']), ('', '', ''))
        legacy = api.present_message({'id': 1, 'sender_id': 9, 'body': 'oi', 'created_at': 1}, VIEWER)
        self.assertEqual(legacy['image_url'], '')
        with self.assertRaises(APIError):
            api.present_message(row(1, 10, body=None, image_url=''), VIEWER)

    def test_body_rules_and_preview_with_photo(self):
        self.assertTrue(api.body_error(''))
        self.assertEqual(api.body_error('', has_image=True), '')
        self.assertTrue(api.body_error('x' * 2001, has_image=True))
        self.assertEqual(api.preview('', True), '\U0001F4F7 Foto')
        self.assertEqual(api.preview('  olha\n isso ', True), '\U0001F4F7 olha isso')
        self.assertEqual(api.preview('oi'), 'oi')

    async def test_send_includes_image_only_when_attached_and_checks_echo(self):
        request = AsyncMock(return_value=row(11, 50, sender=VIEWER))
        with patch('Codeboxd_main.services.messages.request', new=request):
            message = await api.send_message('tok', 5, '', 'a' * 32, VIEWER,
                                             image={'url': URL, 'width': 800, 'height': 600})
            self.assertEqual(request.await_args.kwargs['data'], {
                'body': '', 'operation_key': 'a' * 32, 'image_url': URL, 'image_width': 800, 'image_height': 600})
            self.assertEqual(message['image_url'], URL)
            with self.assertRaises(ValueError):
                await api.send_message('tok', 5, '', 'a' * 32, VIEWER, image={'url': 'https://evil.example/x.png'})
        # Resposta sem a foto enviada é inesperada.
        request = AsyncMock(return_value=row(11, 50, sender=VIEWER, body='oi', image_url=''))
        with patch('Codeboxd_main.services.messages.request', new=request), self.assertRaises(APIError):
            await api.send_message('tok', 5, 'oi', 'a' * 32, VIEWER, image={'url': URL})


# --- Seletor de imagem (câmera e galeria, sem área de arrastar) -------------
class ImagePickerComponentTests(unittest.TestCase):
    def test_source_has_no_dropzone_text_and_toggles_capture(self):
        text = (ROOT / 'Codeboxd_main' / 'components' / 'image_picker.py').read_text(encoding='utf-8')
        code = text.split('"""', 2)[2]  # ignora a docstring do módulo
        self.assertNotRegex(code.lower(), r'arrast|solt|drag and drop|dropzone-text')
        self.assertIn("i.setAttribute('capture', 'environment');", code)
        self.assertIn("i.removeAttribute('capture');", code)
        for flag in ('no_drag=True', 'no_click=True', 'no_keyboard=True', 'max_files=1'):
            self.assertIn(flag, code)

    def test_rendered_buttons_open_the_hidden_input_inside_the_click(self):
        from Codeboxd_main.components.image_picker import image_picker
        rendered = str(image_picker('message_image_upload', MessagesState.stage_message_image, compact=True).render())
        self.assertIn('"aria-label":"Tirar foto"', rendered)
        self.assertIn('"aria-label":"Escolher da galeria"', rendered)
        self.assertIn('#message_image_upload-picker input[type=file]', rendered)
        self.assertIn('i.click()', rendered)
        # Abre o seletor no próprio clique (gesto do usuário), sem a fila de eventos do servidor.
        self.assertNotIn('_call_script', rendered)
        self.assertNotIn('arrast', rendered.lower())

    def test_messages_composer_uses_the_picker_not_a_dropzone(self):
        page = (ROOT / 'Codeboxd_main' / 'pages' / 'messages.py').read_text(encoding='utf-8')
        self.assertIn('image_picker(MESSAGE_IMAGE_UPLOAD, M.stage_message_image', page)
        self.assertNotIn('rx.upload(', page)


# --- Estado do compositor ----------------------------------------------------
class MessagePhotoStateTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.state = rx.State(_reflex_internal_init=True).get_substate(MessagesState.get_full_name().split('.'))
        self.state.user_id = VIEWER
        self.state.session_token = 'fixture-session'
        for patcher in (patch.object(MessagesState, '_validate_navigation_session', new=AsyncMock(return_value=True)),
                        patch.dict(os.environ, FLAG_ON)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def patch(self, target, mock):
        patcher = patch(target, new=mock)
        patcher.start()
        self.addCleanup(patcher.stop)
        return mock

    async def open_conversation(self, conversation_id='5', **changes):
        self.patch('Codeboxd_main.state.messages.api.fetch_history', AsyncMock(return_value={
            'conversation': api.present_conversation(header(id=int(conversation_id), **changes)), 'items': [],
            'has_more': False, 'next_before_ts': 0, 'next_before_id': 0}))
        await drain(self.state._show_conversation(conversation_id))

    async def attach(self, content=PNG, name='praia.png'):
        return await drain(self.state.stage_message_image([FakeUpload(content, name)]))

    async def test_stage_validates_by_bytes_and_keeps_only_in_memory(self):
        await self.open_conversation()
        await self.attach(b'<svg onload=alert(1)>', 'foto.png')
        self.assertFalse(self.state.has_attachment)
        self.assertIn('PNG, JPG, WEBP ou GIF', self.state.send_error)
        await self.attach(b'\x89PNG\r\n\x1a\n' + b'x' * (5 * 1024 * 1024))
        self.assertFalse(self.state.has_attachment)
        await self.attach(JPG, 'C:\\fotos\\viagem.jpg')
        self.assertTrue(self.state.has_attachment)
        self.assertEqual(self.state.message_image_name, 'viagem.jpg')
        self.assertEqual(self.state._message_image_mime, 'image/jpeg')
        self.assertEqual(self.state.send_error, '')
        self.state.remove_message_image()
        self.assertFalse(self.state.has_attachment)
        self.assertEqual(self.state._message_image_content, b'')

    async def test_flag_off_hides_attach_and_refuses_staging(self):
        await self.open_conversation()
        with patch.dict(os.environ, {'CLOUDINARY_UPLOADS_ENABLED': 'false'}):
            self.assertFalse(self.state.images_enabled)
            await self.attach()
        self.assertFalse(self.state.has_attachment)
        self.assertTrue(self.state.images_enabled)

    async def test_blocked_conversation_refuses_attachment(self):
        await self.open_conversation(can_send=False, blocked_reason='not_mutual')
        await self.attach()
        self.assertFalse(self.state.has_attachment)

    async def test_photo_only_send_uploads_then_sends_and_clears_composer(self):
        await self.open_conversation()
        await self.attach()
        upload = self.patch('Codeboxd_main.state.messages.upload_message_image', AsyncMock(return_value=image()))
        send = self.patch('Codeboxd_main.state.messages.api.send_message',
                          AsyncMock(return_value=api.present_message(row(3, 30, sender=VIEWER), VIEWER)))
        await drain(self.state.send())
        self.assertEqual(upload.await_args.kwargs, {'owner_id': VIEWER, 'content': PNG, 'mime': 'image/png'})
        self.assertEqual(send.await_args.args[2], '')
        self.assertEqual(send.await_args.kwargs['image'], {'url': URL, 'width': 800, 'height': 600})
        self.assertFalse(self.state.has_attachment)
        self.assertEqual(self.state._pending, {})
        self.assertEqual(self.state.messages[-1]['image_url'], URL)
        self.assertEqual(self.state.inbox[0]['last_message_preview'], '\U0001F4F7 Foto')

    async def test_retry_after_failed_send_reuses_upload_and_operation_key(self):
        await self.open_conversation()
        await self.attach()
        self.state.set_draft('legenda')
        upload = self.patch('Codeboxd_main.state.messages.upload_message_image', AsyncMock(return_value=image()))
        confirmed = api.present_message(row(3, 30, sender=VIEWER, body='legenda'), VIEWER)
        send = self.patch('Codeboxd_main.state.messages.api.send_message',
                          AsyncMock(side_effect=[APIError('tempo', 408), confirmed]))
        await drain(self.state.send())
        self.assertIn('não será duplicada', self.state.send_error)
        self.assertTrue(self.state.has_attachment)
        first_key = send.await_args.args[3]
        await drain(self.state.send())
        upload.assert_awaited_once()
        self.assertEqual(send.await_args.args[3], first_key)
        self.assertEqual(send.await_args.kwargs['image']['url'], URL)
        self.assertEqual(self.state.draft, '')
        self.assertFalse(self.state.has_attachment)

    async def test_upload_failure_keeps_draft_and_photo_without_sending(self):
        await self.open_conversation()
        await self.attach()
        self.state.set_draft('legenda')
        self.patch('Codeboxd_main.state.messages.upload_message_image',
                   AsyncMock(side_effect=APIError('O serviço de imagens não aceitou o envio.')))
        send = self.patch('Codeboxd_main.state.messages.api.send_message', AsyncMock())
        await drain(self.state.send())
        send.assert_not_awaited()
        self.assertFalse(self.state.sending)
        self.assertIn('mensagem foi mantida', self.state.send_error)
        self.assertEqual((self.state.draft, self.state.has_attachment), ('legenda', True))

    async def test_changing_photo_is_a_new_operation(self):
        await self.open_conversation()
        await self.attach()
        upload = self.patch('Codeboxd_main.state.messages.upload_message_image', AsyncMock(return_value=image()))
        send = self.patch('Codeboxd_main.state.messages.api.send_message', AsyncMock(side_effect=APIError('rede')))
        await drain(self.state.send())
        first_key = send.await_args.args[3]
        await self.attach(JPG, 'outra.jpg')
        await drain(self.state.send())
        self.assertEqual(upload.await_count, 2)
        self.assertNotEqual(send.await_args.args[3], first_key)

    async def test_switching_conversation_or_session_discards_photo(self):
        await self.open_conversation()
        await self.attach()
        await self.open_conversation('6')
        self.assertFalse(self.state.has_attachment)
        await self.attach()
        self.state.session_token = 'another-session'
        self.state._sync_owner()
        self.assertFalse(self.state.has_attachment)
        self.assertEqual(self.state._message_image_content, b'')

    async def test_session_switch_during_upload_discards_result(self):
        await self.open_conversation()
        await self.attach()

        async def slow(**kwargs):
            self.state.session_token = 'another-session'
            return image()
        self.patch('Codeboxd_main.state.messages.upload_message_image', AsyncMock(side_effect=slow))
        send = self.patch('Codeboxd_main.state.messages.api.send_message', AsyncMock())
        await drain(self.state.send())
        send.assert_not_awaited()
        self.assertEqual(self.state.messages, [])
        self.assertFalse(self.state.has_attachment)


if __name__ == '__main__':
    unittest.main()
