"""Bloqueio de membros e menu da foto de perfil (bloquear-membros-menu-perfil, 18/12/2026).

Contratos Xano lidos das fontes .xs (lambdas executados localmente com Node) e
estado Reflex com chamadas simuladas. Nada é publicado nem chamado no Xano.
"""
import asyncio
from contextlib import ExitStack
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.social import SocialState

ROOT = Path(__file__).resolve().parents[1]
XANO = ROOT / 'xano'
API = XANO / 'api' / 'codeboxd'
NODE = shutil.which('node')
BLOCK_ROUTES = ('blocks_GET.xs', 'blocks_user_id_PUT.xs', 'blocks_user_id_DELETE.xs')
EITHER_DIRECTION = ('($db.user_block.blocker_id == {a} && $db.user_block.blocked_id == {b}) || '
                    '($db.user_block.blocker_id == {b} && $db.user_block.blocked_id == {a})')


def source(path):
    return (XANO / path).read_text(encoding='utf-8')


def lambdas(path):
    return [json.loads(code) for code in re.findall(r'code = ("(?:[^"\\]|\\.)*")', source(path))]


def run_lambda(code, cases):
    script = ('const code = process.argv[1]; const cases = JSON.parse(process.argv[2]);'
              'const f = new Function("$input", "$var", code);'
              'console.log(JSON.stringify(cases.map(c => f(c.input || {}, c.var || {}))));')
    output = subprocess.run([NODE, '-e', script, code, json.dumps(cases)], capture_output=True, text=True,
                            timeout=30, check=True, encoding='utf-8').stdout
    return json.loads(output)


class BlockSchemaAndRouteTests(unittest.TestCase):
    def test_table_has_unique_pair_and_column_indexes(self):
        table = source('table/user_block.xs')
        self.assertIn('table user_block {', table)
        self.assertIn('{type: "btree|unique", field: [{name: "blocker_id", op: "asc"}, {name: "blocked_id", op: "asc"}]}', table)
        self.assertIn('{type: "btree", field: [{name: "blocker_id", op: "asc"}]}', table)
        self.assertIn('{type: "btree", field: [{name: "blocked_id", op: "asc"}]}', table)

    def test_new_documents_have_unique_guids(self):
        documents = ['table/user_block.xs', *[f'api/codeboxd/{name}' for name in BLOCK_ROUTES]]
        all_guids = re.findall(r'^\s*guid = "([^"]+)"', '\n'.join(
            p.read_text(encoding='utf-8') for p in XANO.rglob('*.xs')), re.M)
        for document in documents:
            with self.subTest(document=document):
                guid = re.search(r'^\s*guid = "([^"]+)"', source(document), re.M).group(1)
                self.assertEqual(all_guids.count(guid), 1)

    def test_routes_check_session_and_active_actor_and_never_take_actor_from_input(self):
        for name in BLOCK_ROUTES:
            with self.subTest(route=name):
                text = (API / name).read_text(encoding='utf-8')
                self.assertIn('auth = "user"', text)
                stack = text.split('stack {', 1)[1].lstrip()
                self.assertTrue(stack.startswith('function.run "Security/require_current_session"'))
                self.assertIn('$actor.account_status != "disabled"', text)
                self.assertNotRegex(text, r'int (blocker_id|actor_id)')

    def test_list_returns_only_ids_blocked_by_the_session(self):
        text = (API / 'blocks_GET.xs').read_text(encoding='utf-8')
        self.assertIn('query "blocks" verb=GET', text)
        self.assertIn('where = $db.user_block.blocker_id == $auth.id\n', text)
        self.assertNotIn('blocked_id == $auth.id', text)
        self.assertIn('response = {blocked_ids: $blocked_ids}', text)

    def test_block_is_idempotent_locks_both_accounts_and_removes_follows_both_ways(self):
        text = (API / 'blocks_user_id_PUT.xs').read_text(encoding='utf-8')
        self.assertIn('query "blocks/{user_id}" verb=PUT', text)
        self.assertIn('precondition ($input.user_id != $auth.id)', text)
        self.assertIn('error_type = "notfound"', text)
        transaction = text.split('db.transaction', 1)[1]
        order = ['field_value = $pair.low\n          lock = true', 'field_value = $pair.high\n          lock = true',
                 '$db.user_block.blocker_id == $auth.id && $db.user_block.blocked_id == $input.user_id',
                 'if ($existing == 0)', 'db.add user_block',
                 '($db.user_follow.follower_id == $auth.id && $db.user_follow.followed_id == $input.user_id) || '
                 '($db.user_follow.follower_id == $input.user_id && $db.user_follow.followed_id == $auth.id)',
                 'db.del user_follow']
        positions = [transaction.index(fragment) for fragment in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('blocked: true}', text)

    def test_unblock_is_idempotent_and_does_not_restore_follows(self):
        text = (API / 'blocks_user_id_DELETE.xs').read_text(encoding='utf-8')
        self.assertIn('query "blocks/{user_id}" verb=DELETE', text)
        self.assertIn('where = $db.user_block.blocker_id == $auth.id && $db.user_block.blocked_id == $input.user_id', text)
        self.assertEqual(re.findall(r'\bdb\.(add|edit|del|patch)\s+(\w+)', text), [('del', 'user_block')])
        self.assertIn('blocked: false}', text)

    def test_follow_refuses_block_in_either_direction_under_lock(self):
        text = (API / 'follows_user_id_PUT.xs').read_text(encoding='utf-8')
        transaction = text.split('db.transaction', 1)[1]
        check = EITHER_DIRECTION.format(a='$auth.id', b='$input.user_id')
        positions = [transaction.index('as $actor_lock'), transaction.index(check),
                     transaction.index('precondition ($blocks == 0)'), transaction.index('db.add user_follow')]
        self.assertEqual(positions, sorted(positions))
        refusal = transaction.split('precondition ($blocks == 0)', 1)[1].split('}', 1)[0]
        # Recusa genérica: não revela o bloqueio.
        self.assertIn('error_type = "accessdenied"', refusal)
        self.assertIn('error = "Operação não permitida."', refusal)

    def test_messages_consider_block_in_either_direction(self):
        eligibility = source('function/messages/eligibility.xs')
        self.assertIn(EITHER_DIRECTION.format(a='$input.actor_id', b='$input.other_id'), eligibility)
        opening = (API / 'conversations_POST.xs').read_text(encoding='utf-8').split('else {', 1)[1]
        self.assertLess(opening.index('precondition ($eligibility.blocked == false)'), opening.index('db.add conversation'))
        send = (API / 'conversations_conversation_id_messages_POST.xs').read_text(encoding='utf-8')
        self.assertLess(send.index('precondition ($eligibility.blocked == false)'), send.index('db.add private_message'))
        for text in (opening, send):
            refusal = text.split('precondition ($eligibility.blocked == false)', 1)[1].split('}', 1)[0]
            self.assertIn('error_type = "accessdenied"', refusal)
            self.assertNotIn('bloque', refusal.lower())

    def test_inbox_hides_conversations_with_members_blocked_by_the_session(self):
        text = (API / 'conversations_GET.xs').read_text(encoding='utf-8')
        loop = text.split('foreach ($page_rows.items)', 1)[1]
        self.assertIn('where = $db.user_block.blocker_id == $auth.id && $db.user_block.blocked_id == $other_id', loop)
        self.assertNotIn('blocked_id == $auth.id', loop)
        guarded = loop.split('if ($blocked_by_me == 0) {', 1)[1]
        self.assertIn('var.update $items { value = $items|push:$presented }', guarded)
        self.assertEqual(loop.count('var.update $items'), 1)


@unittest.skipUnless(NODE, 'node indisponível')
class BlockLambdaTests(unittest.TestCase):
    def test_eligibility_refuses_blocked_pair_with_generic_reason(self):
        code = lambdas('function/messages/eligibility.xs')[0]
        active = {'id': 9, 'account_status': 'active'}

        def case(blocks, a=1, b=1):
            return {'input': {'actor_id': 7, 'other_id': 9},
                    'var': {'other': active, 'actor_follows': a, 'other_follows': b, 'blocks': blocks}}
        free, blocked, blocked_no_follow = run_lambda(code, [case(0), case(1), case(1, a=0, b=0)])
        self.assertTrue(free['can_send'])
        self.assertFalse(free['blocked'])
        for result in (blocked, blocked_no_follow):
            self.assertTrue(result['blocked'])
            self.assertFalse(result['can_send'])
            self.assertFalse(result['mutual'])
            # Mesmo motivo de quem não se segue: o bloqueado não descobre o bloqueio.
            self.assertEqual(result['reason'], 'not_mutual')

    def test_block_list_returns_only_positive_ids(self):
        code = lambdas('api/codeboxd/blocks_GET.xs')[0]
        result = run_lambda(code, [{'var': {'rows': [{'blocked_id': 9}, {'blocked_id': 0}, {'blocked_id': 4}]}},
                                   {'var': {'rows': None}}])
        self.assertEqual(result, [[9, 4], []])

    def test_block_pair_is_ordered(self):
        code = lambdas('api/codeboxd/blocks_user_id_PUT.xs')[0]
        result = run_lambda(code, [{'input': {'user_id': 3}, 'var': {'actor_id': 7}},
                                   {'input': {'user_id': 9}, 'var': {'actor_id': 7}}])
        self.assertEqual(result, [{'low': 3, 'high': 7}, {'low': 7, 'high': 9}])


async def drain(event):
    events = []
    if hasattr(event, '__aiter__'):
        async for item in event:
            if item is not None:
                events.append(item)
    elif asyncio.iscoroutine(event):
        item = await event
        if item is not None:
            events.append(item)
    elif event is not None:
        events.append(event)
    return events


class BlockStateTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.s = rx.State(_reflex_internal_init=True).get_substate(SocialState.get_full_name().split('.'))
        self.s.user_id = self.s._identity = 7
        self.s.session_token = 'fixture-session'
        self.s.router.url.path = '/feed'

    def mocks(self, callback):
        stack = ExitStack()
        stack.enter_context(patch.object(SocialState, '_require_user', new=AsyncMock(return_value=True)))
        stack.enter_context(patch.object(SocialState, '_validate_navigation_session', new=AsyncMock(return_value=True)))
        stack.enter_context(patch.object(SocialState, '_call', new=AsyncMock(side_effect=callback)))
        return stack

    async def test_relations_load_blocks_and_optionally_following(self):
        calls = []

        async def call(method, path, *args, **kwargs):
            calls.append((method, path, kwargs.get('paginate', True)))
            if path == '/blocks':
                return {'blocked_ids': [9, '004', 0, 'x', 9]}
            return {'following': [{'followed_id': 2}, {'followed_id': 3}]}
        with self.mocks(call):
            await drain(self.s.load_relations(False))
            self.assertEqual(self.s.blocked_ids, ['9', '4'])
            self.assertEqual(self.s.following_ids, [])
            await drain(self.s.load_relations(True))
        self.assertEqual(self.s.following_ids, ['2', '3'])
        self.assertEqual(calls[0], ('GET', '/blocks', False))
        self.assertEqual(calls[-1][:2], ('GET', '/profiles/7'))

    async def test_relations_keep_state_when_route_is_missing_and_clear_for_visitors(self):
        self.s.blocked_ids = ['9']
        with self.mocks(AsyncMock(side_effect=APIError('Não encontrado', 404))):
            await drain(self.s.load_relations(False))
        self.assertEqual(self.s.blocked_ids, ['9'])
        self.assertEqual(self.s.notice, '')
        self.s.user_id = 0
        with self.mocks(AsyncMock()) :
            await drain(self.s.load_relations(False))
        self.assertEqual(self.s.blocked_ids, [])

    async def test_ask_block_chooses_action_and_rejects_self_or_invalid(self):
        self.s.profile_menu_key = 'post-1'
        self.s.ask_block('009', 'Ana')
        self.assertEqual((self.s.block_confirm_user, self.s.block_confirm_action, self.s.block_confirm_name),
                         ('9', 'block', 'Ana'))
        self.assertEqual(self.s.profile_menu_key, '')
        self.s.blocked_ids = ['9']
        self.s.ask_block('9', '')
        self.assertEqual((self.s.block_confirm_action, self.s.block_confirm_name), ('unblock', 'este membro'))
        self.s.set_block_confirm_open(False)
        for value in ('7', 'x', '0', True):
            self.s.ask_block(value, 'Eu')
            self.assertEqual(self.s.block_confirm_user, '')

    async def test_confirmed_block_updates_ids_and_removes_follow(self):
        self.s.following_ids = ['9', '2']
        methods = []

        async def call(method, path, *args, **kwargs):
            self.assertEqual(path, '/blocks/9')
            methods.append(method)
            return {'blocker_id': 7, 'blocked_id': 9, 'blocked': method == 'PUT'}
        with self.mocks(call):
            self.s.ask_block('9', 'Ana')
            await drain(self.s.confirm_block())
            self.assertEqual(self.s.blocked_ids, ['9'])
            self.assertEqual(self.s.following_ids, ['2'])
            self.assertEqual(self.s.block_confirm_user, '')
            self.assertIn('bloqueado', self.s.notice)
            self.s.ask_block('9', 'Ana')
            self.assertEqual(self.s.block_confirm_action, 'unblock')
            await drain(self.s.confirm_block())
        self.assertEqual(methods, ['PUT', 'DELETE'])
        self.assertEqual(self.s.blocked_ids, [])
        # Desbloquear não restaura o seguir.
        self.assertEqual(self.s.following_ids, ['2'])
        self.assertEqual(self.s.block_pending, [])

    async def test_block_failures_keep_state_and_dialog_open(self):
        for failure, expected in ((APIError('x', 403), 'Operação não permitida.'),
                                  (APIError('x', 404), 'Membro não encontrado.'),
                                  ({'blocked_id': 9, 'blocked': 'yes'}, 'confirmar')):
            with self.subTest(expected=expected):
                callback = AsyncMock(side_effect=failure) if isinstance(failure, APIError) else AsyncMock(return_value=failure)
                with self.mocks(callback):
                    self.s.ask_block('9', 'Ana')
                    await drain(self.s.confirm_block())
                self.assertEqual(self.s.blocked_ids, [])
                self.assertEqual(self.s.block_confirm_user, '9')
                self.assertIn(expected, self.s.block_error)
                self.assertEqual(self.s.block_pending, [])
                self.s.set_block_confirm_open(False)

    async def test_block_in_messages_refreshes_inbox_and_conversation(self):
        self.s.router.url.path = '/mensagens/5'
        with self.mocks(AsyncMock(return_value={'blocker_id': 7, 'blocked_id': 9, 'blocked': True})):
            self.s.ask_block('9', 'Ana')
            events = await drain(self.s.confirm_block())
        names = ' '.join(str(event) for event in events)
        self.assertIn('load_inbox', names)
        self.assertIn('refresh_conversation', names)

    async def test_follow_is_refused_locally_while_blocked(self):
        self.s.blocked_ids = ['9']
        with self.mocks(AsyncMock()) as _:
            with patch.object(SocialState, '_call', new=AsyncMock()) as call:
                await drain(self.s.follow('9'))
                call.assert_not_awaited()
        self.assertIn('Desbloqueie', self.s.notice)

    async def test_session_change_clears_block_state(self):
        self.s.blocked_ids = ['9']; self.s.block_pending = ['9']; self.s.profile_menu_key = 'thread'
        self.s.block_confirm_user = '9'; self.s.block_confirm_action = 'block'
        self.s._reset_personal()
        self.assertEqual((self.s.blocked_ids, self.s.block_pending, self.s.profile_menu_key,
                          self.s.block_confirm_user, self.s.block_confirm_action), ([], [], '', '', ''))

    async def test_menu_open_state_is_per_instance(self):
        self.s.open_profile_menu('post-1')
        self.s.set_profile_menu('post-2', False)
        self.assertEqual(self.s.profile_menu_key, 'post-1')
        self.s.set_profile_menu('post-2', True)
        self.assertEqual(self.s.profile_menu_key, 'post-2')
        self.s.set_profile_menu('post-2', False)
        self.assertEqual(self.s.profile_menu_key, '')


class BlockMenuPageTests(unittest.TestCase):
    def test_menu_is_applied_to_every_requested_avatar(self):
        social = (ROOT / 'Codeboxd_main/pages/social.py').read_text(encoding='utf-8')
        messages = (ROOT / 'Codeboxd_main/pages/messages.py').read_text(encoding='utf-8')
        for key in ("'post-'+p['id']", "context+'-'+p['user_id']", "'profile-header'"):
            self.assertIn(key, social)
        self.assertIn("'thread'", messages)
        self.assertIn("person_card(p,'followers')", social)
        self.assertIn("person_card(p,'following')", social)
        self.assertIn("S.is_authenticated & (user_id != '') & (user_id != S.user_id.to_string())", social)
        self.assertIn('on_mouse_enter=S.open_profile_menu(key)', social)
        self.assertIn('on_open_change=lambda opened: S.set_profile_menu(key, opened)', social)

    def test_pages_render(self):
        from Codeboxd_main.pages import messages, social
        for page in (social.feed_page, social.community_page, social.profile_page, messages.conversation_page):
            with self.subTest(page=page.__name__):
                self.assertIn('profile-menu-trigger', str(page().render()))


if __name__ == '__main__':
    unittest.main()
