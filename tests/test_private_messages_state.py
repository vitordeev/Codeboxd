"""Mensagens privadas no Reflex: cliente, estado da conversa, envio idempotente e sessão.

Todas as chamadas ao Xano são simuladas; nenhum teste usa rede ou credenciais reais.
"""
import inspect
import time
import unittest
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services import messages as api
from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.messages import MessagesState

VIEWER = 7
OTHER = 9


def row(mid, ts, sender=OTHER, body=None):
    return {'id': mid, 'conversation_id': 5, 'sender_id': sender, 'body': body or f'm{mid}', 'created_at': ts}


def header(**changes):
    return {'id': 5, 'other_user_id': OTHER, 'other_status': 'active', 'other_display_name': 'Outra Pessoa',
            'other_username': 'outra', 'other_avatar_url': '', 'can_send': True, 'blocked_reason': '', **changes}


def presented(mid, ts, sender=OTHER, body=None):
    return api.present_message(row(mid, ts, sender, body), VIEWER)


async def drain(result):
    events = []
    if inspect.isasyncgen(result):
        async for event in result:
            events.append(event)
    elif inspect.isawaitable(result):
        events.append(await result)
    else:
        events.append(result)
    return [event for event in events if event is not None]


def redirects_to_login(events):
    return any('/login' in str(event) for event in events)


class MessageServiceTests(unittest.IsolatedAsyncioTestCase):
    def test_normalization_matches_server_policy(self):
        self.assertEqual(api.normalize_body('  oi\r\ntudo bem?\r  '), 'oi\ntudo bem?')
        self.assertEqual(api.normalize_body(None), '')
        self.assertTrue(api.body_error(api.normalize_body('   \n\t ')))
        self.assertEqual(api.body_error('x' * 2000), '')
        self.assertTrue(api.body_error('x' * 2001))
        self.assertEqual(api.body_error('\U0001F600' * 2000), '')

    def test_operation_keys_are_unique_and_valid(self):
        keys = {api.new_operation_key() for _ in range(50)}
        self.assertEqual(len(keys), 50)
        self.assertTrue(all(api.valid_operation_key(k) for k in keys))
        for bad in ('', 'short', 'a' * 65, '../' + 'a' * 20, None):
            self.assertFalse(api.valid_operation_key(bad))

    def test_merge_orders_by_timestamp_then_id_without_duplicates(self):
        current = [presented(3, 1000), presented(4, 1000)]
        incoming = [presented(2, 1000), presented(4, 1000), presented(1, 900), presented(5, 1100)]
        merged = api.merge_messages(current, incoming)
        self.assertEqual([m['id'] for m in merged], ['1', '2', '3', '4', '5'])

    def test_disabled_participant_identity_is_hidden(self):
        result = api.present_conversation(header(other_status='disabled', other_display_name='Nome Real',
                                                 other_username='real', other_avatar_url='https://x/a.png',
                                                 can_send=True))
        self.assertEqual(result['other_display_name'], 'Conta desativada')
        self.assertEqual(result['other_username'], '')
        self.assertEqual(result['other_avatar_url'], '')
        self.assertEqual(result['can_send'], 'false')

    def test_present_message_rejects_malformed_rows(self):
        for bad in ({'id': 0, 'sender_id': 1, 'body': 'x', 'created_at': 1},
                    {'id': 1, 'sender_id': True, 'body': 'x', 'created_at': 1},
                    {'id': 1, 'sender_id': 2, 'body': None, 'created_at': 1},
                    {'id': 1, 'sender_id': 2, 'body': 'x', 'created_at': -1}, 'x'):
            with self.assertRaises(APIError):
                api.present_message(bad, VIEWER)

    async def test_history_requires_matching_header_and_sends_cursor_only_when_paging(self):
        request = AsyncMock(return_value={'conversation': header(), 'items': [row(2, 10), row(1, 10)],
                                          'has_more': True, 'next_before_ts': 10, 'next_before_id': 1})
        with patch('Codeboxd_main.services.messages.request', new=request):
            page = await api.fetch_history('tok', 5, VIEWER)
            self.assertEqual(request.await_args.kwargs['params'], {'per_page': 30})
            await api.fetch_history('tok', 5, VIEWER, before_ts=10, before_id=1)
            self.assertEqual(request.await_args.kwargs['params'], {'per_page': 30, 'before_ts': 10, 'before_id': 1})
            self.assertEqual((page['next_before_ts'], page['next_before_id']), (10, 1))
            with self.assertRaises(APIError):
                await api.fetch_history('tok', 6, VIEWER)

    async def test_send_never_sends_sender_and_report_never_sends_snapshot(self):
        request = AsyncMock(return_value=row(11, 50, sender=VIEWER, body='oi'))
        with patch('Codeboxd_main.services.messages.request', new=request):
            await api.send_message('tok', 5, 'oi', 'a' * 32, VIEWER)
            self.assertEqual(request.await_args.kwargs['data'], {'body': 'oi', 'operation_key': 'a' * 32})
            await api.report_message('tok', 11, 'spam', 'detalhes')
            data = request.await_args.kwargs['data']
            self.assertEqual(data['target_type'], 'message')
            self.assertNotIn('target_snapshot', data)
        request = AsyncMock(return_value=row(11, 50, sender=OTHER, body='oi'))
        with patch('Codeboxd_main.services.messages.request', new=request), self.assertRaises(APIError):
            await api.send_message('tok', 5, 'oi', 'a' * 32, VIEWER)


class MessagesStateTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.state = rx.State(_reflex_internal_init=True).get_substate(MessagesState.get_full_name().split('.'))
        self.state.user_id = VIEWER
        self.state.session_token = 'fixture-session'
        self.valid = patch.object(MessagesState, '_validate_navigation_session', new=AsyncMock(return_value=True))
        self.valid.start()
        self.addCleanup(self.valid.stop)

    def patch_api(self, name, mock):
        patcher = patch(f'Codeboxd_main.state.messages.api.{name}', new=mock)
        patcher.start()
        self.addCleanup(patcher.stop)
        return mock

    async def open_conversation(self, items=None, **header_changes):
        fetch = self.patch_api('fetch_history', AsyncMock(return_value={
            'conversation': api.present_conversation(header(**header_changes)),
            'items': items if items is not None else [presented(2, 20), presented(1, 10)],
            'has_more': False, 'next_before_ts': 0, 'next_before_id': 0}))
        await drain(self.state._show_conversation('5'))
        return fetch

    # --- carregamento e paginação --------------------------------------------
    async def test_history_is_ordered_and_older_pages_merge_without_gaps_or_duplicates(self):
        # Três mensagens com o mesmo timestamp atravessam a fronteira da página.
        first = {'conversation': api.present_conversation(header()),
                 'items': [presented(6, 300), presented(5, 200), presented(4, 200)],
                 'has_more': True, 'next_before_ts': 200, 'next_before_id': 4}
        second = {'conversation': api.present_conversation(header()),
                  'items': [presented(3, 200), presented(2, 100), presented(1, 100)],
                  'has_more': False, 'next_before_ts': 0, 'next_before_id': 0}
        fetch = self.patch_api('fetch_history', AsyncMock(side_effect=[first, second]))
        await drain(self.state._show_conversation('5'))
        self.assertEqual([m['id'] for m in self.state.messages], ['4', '5', '6'])
        self.assertTrue(self.state.history_has_more)
        await drain(self.state.load_older())
        self.assertEqual(fetch.await_args.kwargs, {'before_ts': 200, 'before_id': 4})
        self.assertEqual([m['id'] for m in self.state.messages], ['1', '2', '3', '4', '5', '6'])
        self.assertFalse(self.state.history_has_more)

    async def test_refresh_merges_new_messages_arriving_between_pages(self):
        await self.open_conversation([presented(2, 20), presented(1, 10)])
        self.patch_api('fetch_history', AsyncMock(return_value={
            'conversation': api.present_conversation(header()),
            'items': [presented(3, 30), presented(2, 20)], 'has_more': True,
            'next_before_ts': 20, 'next_before_id': 2}))
        await drain(self.state.refresh_conversation())
        self.assertEqual([m['id'] for m in self.state.messages], ['1', '2', '3'])

    async def test_third_party_or_missing_conversation_shows_no_content(self):
        self.patch_api('fetch_history', AsyncMock(side_effect=APIError('negado', 403)))
        await drain(self.state._show_conversation('5'))
        self.assertEqual(self.state.messages, [])
        self.assertEqual(self.state.conversation['id'], '')
        self.assertIn('não está disponível', self.state.history_error)

    async def test_invalid_conversation_id_does_not_call_api(self):
        fetch = self.patch_api('fetch_history', AsyncMock())
        for bad in ('abc', '0', '-1', ''):
            await drain(self.state._show_conversation(bad))
        fetch.assert_not_awaited()
        self.assertEqual(self.state.history_error, 'Conversa inválida.')

    async def test_network_error_on_inbox_offers_retry_and_keeps_nothing_stale(self):
        self.patch_api('list_inbox', AsyncMock(side_effect=APIError('Não foi possível conectar.')))
        await drain(self.state.load_inbox())
        self.assertIn('conectar', self.state.inbox_error)
        self.assertFalse(self.state.inbox_loading)
        self.patch_api('list_inbox', AsyncMock(return_value={'items': [api.present_conversation(header())],
                                                             'next_page': 0}))
        await drain(self.state.load_inbox())
        self.assertEqual(self.state.inbox_error, '')
        self.assertEqual(len(self.state.inbox), 1)

    async def test_visitor_is_redirected_without_api_call(self):
        self.state.user_id = 0
        self.state.session_token = ''
        self.valid.stop()
        with patch.object(MessagesState, '_validate_navigation_session', new=AsyncMock(return_value=False)):
            inbox = self.patch_api('list_inbox', AsyncMock())
            events = await drain(self.state.load_inbox())
        self.valid.start()
        self.assertTrue(redirects_to_login(events))
        inbox.assert_not_awaited()

    async def test_revoked_session_clears_private_state_and_redirects(self):
        await self.open_conversation()
        self.state.set_draft('rascunho privado')
        self.patch_api('fetch_history', AsyncMock(side_effect=APIError('expirada', 401)))
        events = await drain(self.state.refresh_conversation())
        self.assertTrue(redirects_to_login(events))
        self.assertEqual(self.state.messages, [])
        self.assertEqual(self.state.draft, '')
        self.assertEqual(self.state._drafts, {})
        self.assertEqual(self.state.user_id, 0)

    async def test_session_switch_during_inbox_load_discards_response(self):
        async def slow(token, page):
            self.state.session_token = 'another-session'
            self.state.user_id = 8
            return {'items': [api.present_conversation(header())], 'next_page': 0}
        self.patch_api('list_inbox', AsyncMock(side_effect=slow))
        await drain(self.state.load_inbox())
        self.assertEqual(self.state.inbox, [])
        self.assertFalse(self.state.inbox_loading)

    async def test_conversation_switch_during_history_load_discards_response(self):
        async def slow(token, cid, viewer, **kwargs):
            self.state._enter_conversation('6')
            return {'conversation': api.present_conversation(header()), 'items': [presented(1, 10)],
                    'has_more': False, 'next_before_ts': 0, 'next_before_id': 0}
        self.patch_api('fetch_history', AsyncMock(side_effect=slow))
        await drain(self.state._show_conversation('5'))
        self.assertEqual(self.state.active_conversation_id, '6')
        self.assertEqual(self.state.messages, [])

    # --- envio ------------------------------------------------------------
    async def test_successful_send_clears_draft_and_updates_history_and_inbox(self):
        await self.open_conversation()
        self.state.inbox = [api.present_conversation(header(id=4)), api.present_conversation(header())]
        self.state.set_draft('  olá\r\nmundo  ')
        send = self.patch_api('send_message', AsyncMock(return_value=presented(3, 30, VIEWER, 'olá\nmundo')))
        await drain(self.state.send())
        self.assertEqual(send.await_args.args[2], 'olá\nmundo')
        self.assertEqual(self.state.draft, '')
        self.assertEqual(self.state._pending, {})
        self.assertEqual([m['id'] for m in self.state.messages], ['1', '2', '3'])
        self.assertEqual(self.state.messages[-1]['mine'], 'true')
        self.assertEqual(self.state.inbox[0]['id'], '5')
        self.assertEqual(self.state.inbox[0]['last_message_preview'], 'olá mundo')
        self.assertEqual(len(self.state.inbox), 2)

    async def test_lost_confirmation_retries_with_same_key_without_duplicate(self):
        await self.open_conversation()
        self.state.set_draft('mensagem importante')
        confirmed = presented(3, 30, VIEWER, 'mensagem importante')
        send = self.patch_api('send_message', AsyncMock(side_effect=[APIError('tempo', 408), confirmed, confirmed]))
        await drain(self.state.send())
        self.assertEqual(self.state.draft, 'mensagem importante')
        self.assertIn('não será duplicada', self.state.send_error)
        first_key = send.await_args.args[3]
        await drain(self.state.send())
        self.assertEqual(send.await_args.args[3], first_key)
        self.assertEqual(self.state.draft, '')
        # Uma confirmação repetida (reentrega idempotente) não duplica a linha.
        self.state._confirm_sent('5', first_key, 'mensagem importante', confirmed)
        self.assertEqual([m['id'] for m in self.state.messages].count('3'), 1)

    async def test_network_error_keeps_draft_and_key_until_text_changes(self):
        await self.open_conversation()
        self.state.set_draft('primeiro texto')
        send = self.patch_api('send_message', AsyncMock(side_effect=APIError('Não foi possível conectar.')))
        await drain(self.state.send())
        first_key = send.await_args.args[3]
        self.assertEqual(self.state._pending['5']['key'], first_key)
        self.state.set_draft('texto editado')
        await drain(self.state.send())
        self.assertNotEqual(send.await_args.args[3], first_key)
        self.assertEqual(self.state.draft, 'texto editado')

    async def test_rate_limit_preserves_draft_and_blocks_resend_until_wait(self):
        await self.open_conversation()
        self.state.set_draft('rápido demais')
        send = self.patch_api('send_message', AsyncMock(side_effect=APIError('Muitas', 429, 45)))
        await drain(self.state.send())
        self.assertIn('45 segundos', self.state.send_error)
        self.assertEqual(self.state.draft, 'rápido demais')
        await drain(self.state.send())
        self.assertEqual(send.await_count, 1)
        self.assertIn('Aguarde', self.state.send_error)
        self.state._send_retry_at = time.monotonic() - 1
        await drain(self.state.send())
        self.assertEqual(send.await_count, 2)

    async def test_rejection_or_key_conflict_drops_key_but_keeps_draft(self):
        await self.open_conversation()
        self.state.set_draft('texto')
        for status in (400, 409, 422):
            send = self.patch_api('send_message', AsyncMock(side_effect=APIError('Conflito', status)))
            await drain(self.state.send())
            self.assertEqual(self.state._pending, {})
            self.assertEqual(self.state.draft, 'texto')
            self.assertIn('rascunho foi mantido', self.state.send_error)
            send.assert_awaited_once()

    async def test_forbidden_send_blocks_composer_and_keeps_history(self):
        await self.open_conversation()
        self.state.set_draft('ainda aqui')
        self.patch_api('send_message', AsyncMock(side_effect=APIError('negado', 403)))
        await drain(self.state.send())
        self.assertFalse(self.state.can_send)
        self.assertEqual(len(self.state.messages), 2)
        self.assertEqual(self.state.draft, 'ainda aqui')

    async def test_blocked_or_disabled_conversation_never_calls_send(self):
        for reason, status in (('unavailable', 'active'), ('not_mutual', 'active'), ('disabled', 'disabled')):
            self.state._enter_conversation('')
            await self.open_conversation(can_send=False, blocked_reason=reason, other_status=status)
            self.state.set_draft('olá')
            send = self.patch_api('send_message', AsyncMock())
            await drain(self.state.send())
            send.assert_not_awaited()
            self.assertTrue(self.state.blocked_notice)
            self.assertEqual(len(self.state.messages), 2)

    async def test_invalid_text_is_not_sent(self):
        await self.open_conversation()
        send = self.patch_api('send_message', AsyncMock())
        for text in ('   \n ', 'x' * 2001):
            self.state.draft = text
            await drain(self.state.send())
            self.assertTrue(self.state.send_error)
        send.assert_not_awaited()

    async def test_session_switch_during_send_discards_response_and_private_state(self):
        await self.open_conversation()
        self.state.set_draft('segredo')

        async def switch(*args):
            self.state.session_token = 'another-session'
            self.state.user_id = 8
            return presented(3, 30, VIEWER, 'segredo')
        self.patch_api('send_message', AsyncMock(side_effect=switch))
        await drain(self.state.send())
        self.assertEqual(self.state.messages, [])
        self.assertEqual(self.state._drafts, {})
        self.assertEqual(self.state._pending, {})
        self.assertEqual(self.state.inbox, [])

    async def test_drafts_are_kept_per_conversation(self):
        await self.open_conversation()
        self.state.set_draft('para a conversa 5')
        self.state._enter_conversation('6')
        self.assertEqual(self.state.draft, '')
        self.state._enter_conversation('5')
        self.assertEqual(self.state.draft, 'para a conversa 5')

    async def test_late_send_confirmation_after_switching_conversation_does_not_leak_into_other_thread(self):
        await self.open_conversation()
        self.state.set_draft('para a 5')

        async def switch(*args):
            self.state._enter_conversation('6')
            return presented(3, 30, VIEWER, 'para a 5')
        self.patch_api('send_message', AsyncMock(side_effect=switch))
        await drain(self.state.send())
        self.assertEqual(self.state.active_conversation_id, '6')
        self.assertEqual(self.state.messages, [])
        self.assertNotIn('5', self.state._drafts)
        self.assertNotIn('5', self.state._pending)

    # --- iniciar pelo perfil ----------------------------------------------
    async def test_start_conversation_from_profile(self):
        opener = self.patch_api('open_conversation', AsyncMock(return_value={'id': 5, 'created': False}))
        events = await drain(self.state.start_conversation(str(OTHER)))
        opener.assert_awaited_once_with('fixture-session', OTHER)
        self.assertTrue(any('/mensagens/5' in str(event) for event in events))
        self.assertEqual(self.state.opening_user, '')

    async def test_start_conversation_with_self_or_invalid_id_does_not_call_api(self):
        opener = self.patch_api('open_conversation', AsyncMock())
        for value in (str(VIEWER), 'abc', '0'):
            await drain(self.state.start_conversation(value))
            self.assertTrue(self.state.open_error)
        opener.assert_not_awaited()

    async def test_start_conversation_refusal_does_not_mention_follow_or_online(self):
        self.patch_api('open_conversation', AsyncMock(side_effect=APIError('negado', 403)))
        await drain(self.state.start_conversation(str(OTHER)))
        self.assertEqual(self.state.open_error, 'Não é possível conversar com este membro.')
        self.assertNotIn('ativas', self.state.open_error)
        self.assertEqual(self.state.open_error_user, str(OTHER))

    async def test_visitor_start_conversation_redirects(self):
        self.state.user_id = 0
        self.state.session_token = ''
        opener = self.patch_api('open_conversation', AsyncMock())
        events = await drain(self.state.start_conversation(str(OTHER)))
        self.assertTrue(redirects_to_login(events))
        opener.assert_not_awaited()

    # --- denúncia -----------------------------------------------------------
    async def test_report_only_messages_from_other_participant(self):
        await self.open_conversation([presented(2, 20, VIEWER), presented(1, 10, OTHER)])
        self.state.open_message_report('2')
        self.assertEqual(self.state.message_report_id, '')
        self.state.open_message_report('999')
        self.assertEqual(self.state.message_report_id, '')
        self.state.open_message_report('1')
        self.assertEqual(self.state.message_report_id, '1')

    async def test_report_validation_and_submission(self):
        await self.open_conversation()
        self.state.open_message_report('1')
        report = self.patch_api('report_message', AsyncMock(return_value={'id': 1, 'status': 'pending'}))
        await drain(self.state.submit_message_report({'reason': 'spam', 'description': '   '}))
        await drain(self.state.submit_message_report({'reason': 'invalido', 'description': 'texto'}))
        report.assert_not_awaited()
        await drain(self.state.submit_message_report({'reason': 'harassment', 'description': ' ofensivo '}))
        report.assert_awaited_once_with('fixture-session', 1, 'harassment', 'ofensivo')
        self.assertEqual(self.state.message_report_id, '')
        self.assertIn('não foi alterada', self.state.message_report_notice)

    async def test_report_out_of_reach_or_rate_limited_keeps_dialog(self):
        await self.open_conversation()
        self.state.open_message_report('1')
        self.patch_api('report_message', AsyncMock(side_effect=APIError('nada', 404)))
        await drain(self.state.submit_message_report({'reason': 'spam', 'description': 'x'}))
        self.assertEqual(self.state.message_report_id, '1')
        self.assertIn('não está disponível', self.state.message_report_error)
        self.patch_api('report_message', AsyncMock(side_effect=APIError('muitas', 429, 12)))
        await drain(self.state.submit_message_report({'reason': 'spam', 'description': 'x'}))
        self.assertIn('12 segundos', self.state.message_report_error)
        self.assertEqual(self.state.message_report_description, 'x')


if __name__ == '__main__':
    unittest.main()
