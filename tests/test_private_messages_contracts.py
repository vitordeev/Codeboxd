"""Contratos Xano das mensagens privadas: leitura das fontes .xs e execução local
dos api.lambda com dados sintéticos. Nada é publicado nem chamado no Xano."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
XANO = ROOT / 'xano'
API = XANO / 'api' / 'codeboxd'
NEW_ENDPOINTS = ('conversations_POST.xs', 'conversations_GET.xs',
                 'conversations_conversation_id_messages_GET.xs',
                 'conversations_conversation_id_messages_POST.xs')
NODE = shutil.which('node')


def source(path):
    return (XANO / path).read_text(encoding='utf-8')


def lambdas(path):
    return [json.loads(code) for code in re.findall(r'code = ("(?:[^"\\]|\\.)*")', source(path))]


def run_lambda(code, cases):
    """Executa o corpo do lambda como o Xano: function($input, $var)."""
    script = ('const code = process.argv[1]; const cases = JSON.parse(process.argv[2]);'
              'const f = new Function("$input", "$var", code);'
              'console.log(JSON.stringify(cases.map(c => f(c.input || {}, c.var || {}))));')
    output = subprocess.run([NODE, '-e', script, code, json.dumps(cases)],
                            capture_output=True, text=True, timeout=30, check=True, encoding='utf-8').stdout
    return json.loads(output)


class PrivateMessagesSchemaTests(unittest.TestCase):
    def test_conversation_has_one_row_per_ordered_pair_and_inbox_indexes(self):
        table = source('table/conversation.xs')
        self.assertIn('{type: "btree|unique", field: [{name: "pair_key", op: "asc"}]}', table)
        self.assertIn('{type: "btree|unique", field: [{name: "user_low_id", op: "asc"}, {name: "user_high_id", op: "asc"}]}', table)
        for column in ('user_low_id', 'user_high_id'):
            self.assertIn(f'{{name: "{column}", op: "asc"}}, {{name: "last_activity_at", op: "desc"}}, {{name: "id", op: "desc"}}', table)

    def test_message_has_idempotency_key_and_history_index(self):
        table = source('table/private_message.xs')
        self.assertIn('{type: "btree|unique", field: [{name: "identity_key", op: "asc"}]}', table)
        self.assertIn('{name: "conversation_id", op: "asc"}, {name: "created_at", op: "desc"}, {name: "id", op: "desc"}', table)
        self.assertIn('{name: "sender_id", op: "asc"}, {name: "created_at", op: "desc"}', table)
        # Texto opcional desde enviar-fotos-mensagens: mensagem só com foto é válida.
        self.assertIn('text body? filters=max:2000', table)
        self.assertIn('text image_url? filters=trim|max:500', table)

    def test_every_new_document_has_a_unique_guid(self):
        documents = ['table/conversation.xs', 'table/private_message.xs', 'function/messages/eligibility.xs',
                     *[f'api/codeboxd/{name}' for name in NEW_ENDPOINTS]]
        all_guids = re.findall(r'^\s*guid = "([^"]+)"', '\n'.join(
            p.read_text(encoding='utf-8') for p in XANO.rglob('*.xs')), re.M)
        for document in documents:
            with self.subTest(document=document):
                guid = re.search(r'^\s*guid = "([^"]+)"', source(document), re.M).group(1)
                self.assertEqual(all_guids.count(guid), 1)


class PrivateMessagesEndpointTests(unittest.TestCase):
    def test_every_route_checks_session_and_active_actor(self):
        for name in NEW_ENDPOINTS:
            with self.subTest(endpoint=name):
                text = (API / name).read_text(encoding='utf-8')
                self.assertIn('auth = "user"', text)
                self.assertIn('function.run "Security/require_current_session"', text)
                # Mesmo padrão das demais ações de membro: status vazio conta como ativo.
                self.assertIn('$actor.account_status != "disabled"', text)
                self.assertNotIn('$actor.account_status == "active")', text)
                # O remetente/ator nunca vem da entrada.
                self.assertNotRegex(text, r'int (sender_id|actor_id|from_user_id)')

    def test_participation_is_checked_before_any_history_or_send(self):
        for name in ('conversations_conversation_id_messages_GET.xs', 'conversations_conversation_id_messages_POST.xs'):
            with self.subTest(endpoint=name):
                text = (API / name).read_text(encoding='utf-8')
                check = text.index('($conversation.user_low_id == $auth.id || $conversation.user_high_id == $auth.id)')
                self.assertLess(check, text.index('db.query private_message'))
                self.assertIn('error = "Conversa indisponível."', text)
                self.assertNotIn('error_type = "notfound"', text.split('db.get conversation', 1)[1].split('db.query', 1)[0])

    def test_open_serializes_pair_and_requires_eligibility_only_to_create(self):
        text = (API / 'conversations_POST.xs').read_text(encoding='utf-8')
        self.assertIn('precondition ($input.user_id != $auth.id)', text)
        transaction = text.split('db.transaction', 1)[1]
        self.assertIn('field_value = $pair.low\n          lock = true', transaction)
        self.assertIn('where = $db.conversation.pair_key == $pair.key', transaction)
        existing, create = transaction.split('else {', 1)
        self.assertNotIn('$eligibility.mutual', text)
        self.assertNotIn('$eligibility.blocked', existing)
        self.assertLess(create.index('$eligibility.blocked == false'), create.index('db.add conversation'))
        self.assertLess(create.index('$eligibility.other_active'), create.index('db.add conversation'))

    def test_inbox_is_restricted_to_participant_and_bounded(self):
        text = (API / 'conversations_GET.xs').read_text(encoding='utf-8')
        self.assertIn('int per_page?=20 filters=min:1|max:50', text)
        self.assertIn('where = ($db.conversation.user_low_id == $auth.id || $db.conversation.user_high_id == $auth.id)', text)
        self.assertIn('sort = {conversation.last_activity_at: "desc", conversation.id: "desc"}', text)

    def test_history_cursor_is_validated_against_the_same_conversation(self):
        text = (API / 'conversations_conversation_id_messages_GET.xs').read_text(encoding='utf-8')
        self.assertIn('int per_page?=30 filters=min:1|max:50', text)
        self.assertIn('int before_ts?=0 filters=min:0', text)
        self.assertIn('int before_id?=0 filters=min:0', text)
        self.assertIn('$anchor.conversation_id == $conversation.id && $anchor.created_at == $input.before_ts', text)
        self.assertIn(HISTORY_WHERE, text)
        self.assertIn('sort = {private_message.created_at: "desc", private_message.id: "desc"}', text)

    def test_send_locks_checks_idempotency_eligibility_and_rate_limit_in_order(self):
        text = (API / 'conversations_conversation_id_messages_POST.xs').read_text(encoding='utf-8')
        transaction = text.split('db.transaction', 1)[1]
        order = ['field_value = $auth.id\n          lock = true', 'field_value = $input.conversation_id\n          lock = true',
                 'var $identity_key { value = $conversation.id ~ ":" ~ $auth.id ~ ":" ~ $input.operation_key }',
                 '$db.private_message.identity_key == $identity_key',
                 "String(e.body || '') === $var.normalized.body && String(e.image_url || '') === $var.normalized.image_url",
                 'precondition ($same_operation)',
                 '$eligibility.other_active', '$eligibility.blocked == false',
                 'var $window_start { value = now|add_secs_to_timestamp:-60 }',
                 'precondition ($recent_sends < 20)', 'db.add private_message', 'db.edit conversation']
        positions = [transaction.index(fragment) for fragment in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('error_type = "toomanyrequests"', transaction)
        self.assertIn('$db.private_message.created_at > $window_start', transaction)
        # Filtro de data fora do where (não funciona dentro dele no Xano).
        self.assertNotRegex(text, r'where = [^\n]*add_secs_to_timestamp')
        self.assertIn('sender_id: $auth.id', text)
        self.assertIn('last_activity_at: $created.created_at, last_message_id: $created.id', text)

    def test_reports_build_message_snapshot_from_persisted_records(self):
        text = (API / 'reports_POST.xs').read_text(encoding='utf-8')
        branch = text.split('if ($input.target_type == "message") {', 1)[1].split('if ($input.target_type == "post")', 1)[0]
        self.assertNotIn('$input.target_snapshot', branch)
        self.assertIn('db.get private_message', branch)
        self.assertIn('($target_conversation.user_low_id == $auth.id || $target_conversation.user_high_id == $auth.id)', branch)
        self.assertIn('precondition ($target.sender_id != $auth.id)', branch)
        self.assertIn('paging: {page: 1, per_page: 5, metadata: false}', branch)
        self.assertIn('$db.private_message.conversation_id == $target.conversation_id', branch)
        self.assertEqual(re.findall(r'\bdb\.(add|edit|del|patch|truncate)\s+(\w+)', text), [('add', 'report')])

    def test_message_snapshot_is_admin_only_and_never_removes_the_conversation(self):
        listing = (API / 'admin_reports_GET.xs').read_text(encoding='utf-8')
        self.assertIn('$actor.account_status == "active" && $actor.role == "admin"', listing)
        removal = (API / 'admin_reports_id_remove_target_POST.xs').read_text(encoding='utf-8')
        self.assertIn('precondition ($report.target_type == "post" || $report.target_type == "media" || '
                      '$report.target_type == "comment" || $report.target_type == "review")', removal)
        for path in XANO.rglob('*.xs'):
            with self.subTest(path=path.name):
                self.assertNotRegex(path.read_text(encoding='utf-8'), r'db\.(del|edit|patch) private_message')


# Cláusula do histórico replicada em Python para simular a paginação.
HISTORY_WHERE = ('where = $db.private_message.conversation_id == $conversation.id && ($input.before_id == 0 || '
                 '$db.private_message.created_at < $input.before_ts || ($db.private_message.created_at == '
                 '$input.before_ts && $db.private_message.id < $input.before_id))')


@unittest.skipUnless(NODE, 'node indisponível')
class PrivateMessagesLambdaTests(unittest.TestCase):
    def test_send_normalizes_and_validates_text_and_operation_key(self):
        code = lambdas('api/codeboxd/conversations_conversation_id_messages_POST.xs')[0]
        key = 'a' * 32
        cases = [{'input': {'body': '  olá\r\nmundo\r ', 'operation_key': key}},
                 {'input': {'body': '   \n\t ', 'operation_key': key}},
                 {'input': {'body': 'x' * 2000, 'operation_key': key}},
                 {'input': {'body': 'x' * 2001, 'operation_key': key}},
                 {'input': {'body': '\U0001F600' * 2000, 'operation_key': key}},
                 {'input': {'body': 'oi', 'operation_key': 'curta'}},
                 {'input': {'body': 'oi', 'operation_key': '../' + 'a' * 20}},
                 {'input': {'body': 'linha 1\n\n   linha 2 ' + 'y' * 200, 'operation_key': key}}]
        result = run_lambda(code, cases)
        self.assertEqual(result[0], {'body': 'olá\nmundo', 'image_url': '', 'image_width': 0, 'image_height': 0,
                                     'preview': 'olá mundo'})
        self.assertEqual(result[1], False)
        self.assertEqual(len(result[2]['body']), 2000)
        self.assertEqual(result[3], False)
        self.assertNotEqual(result[4], False)
        self.assertEqual(result[5:7], [False, False])
        self.assertEqual(len(result[7]['preview']), 140)
        self.assertNotIn('\n', result[7]['preview'])

    def test_eligibility_allows_any_active_member_without_follow(self):
        # Desde 18/12/2026 (corrigir-testes-colaborador-deploy) não se exige seguir mútuo.
        code = lambdas('function/messages/eligibility.xs')[0]
        text = (XANO / 'function/messages/eligibility.xs').read_text(encoding='utf-8')
        self.assertNotIn('user_follow', text)
        active = {'id': 9, 'account_status': 'active'}

        def case(other=active, actor=7, other_id=9, blocks=0):
            return {'input': {'actor_id': actor, 'other_id': other_id},
                    'var': {'other': other, 'blocks': blocks}}
        result = run_lambda(code, [case(), case(other={'id': 9, 'account_status': 'disabled'}),
                                   case(other=None), case(actor=9, other_id=9), case(blocks=1)])
        self.assertTrue(result[0]['can_send'])
        self.assertEqual(result[0]['reason'], '')
        self.assertEqual([r['reason'] for r in result[1:]], ['disabled', 'not_found', 'not_found', 'unavailable'])
        self.assertTrue(all(r['can_send'] is False for r in result[1:]))

    def test_pair_key_is_order_independent(self):
        code = lambdas('api/codeboxd/conversations_POST.xs')[0]
        result = run_lambda(code, [{'input': {'user_id': 9}, 'var': {'actor_id': 7}},
                                   {'input': {'user_id': 7}, 'var': {'actor_id': 9}}])
        self.assertEqual(result[0], result[1])
        self.assertEqual(result[0], {'low': 7, 'high': 9, 'key': '7:9'})

    def test_disabled_participant_is_presented_without_identity(self):
        code = lambdas('api/codeboxd/conversations_GET.xs')[1]
        result = run_lambda(code, [{'var': {'row': {'id': 5, 'last_message_preview': 'oi', 'last_activity_at': 10, 'last_sender_id': 9},
                                            'other_user': {'id': 9, 'account_status': 'disabled'}, 'other_id': 9,
                                            'other_profile': {'display_name': 'Nome', 'username': 'nome', 'avatar_url': 'u'}}}])
        self.assertEqual(result[0]['other_display_name'], 'Conta desativada')
        self.assertEqual((result[0]['other_username'], result[0]['other_avatar_url']), ('', ''))

    def test_history_pagination_with_repeated_timestamps_and_new_messages_between_pages(self):
        page_code = lambdas('api/codeboxd/conversations_conversation_id_messages_GET.xs')[0]
        # Mensagens de duas conversas; várias compartilham o mesmo timestamp.
        table = [{'id': i, 'conversation_id': 5 if i % 4 else 6, 'created_at': 1000 + (i // 3) * 10}
                 for i in range(1, 40)]

        def query(before_ts, before_id, size):
            rows = [m for m in table if m['conversation_id'] == 5 and (
                before_id == 0 or m['created_at'] < before_ts
                or (m['created_at'] == before_ts and m['id'] < before_id))]
            rows.sort(key=lambda m: (m['created_at'], m['id']), reverse=True)
            return rows[:size + 1]

        expected = sorted((m for m in table if m['conversation_id'] == 5),
                          key=lambda m: (m['created_at'], m['id']), reverse=True)
        seen, cursor, pages = [], (0, 0), 0
        while True:
            rows = query(*cursor, 4)
            page = run_lambda(page_code, [{'input': {'per_page': 4}, 'var': {'rows': rows}}])[0]
            seen.extend(m['id'] for m in page['items'])
            pages += 1
            # Mensagens novas chegam entre as páginas e não podem afetar as antigas.
            table.append({'id': 100 + pages, 'conversation_id': 5, 'created_at': 5000 + pages})
            if not page['has_more']:
                break
            cursor = (page['next_before_ts'], page['next_before_id'])
        self.assertEqual(seen, [m['id'] for m in expected])
        self.assertEqual(len(seen), len(set(seen)))

    def test_report_snapshot_contains_message_and_up_to_five_previous_in_order(self):
        code = lambdas('api/codeboxd/reports_POST.xs')[0]
        target = {'id': 20, 'conversation_id': 5, 'sender_id': 9, 'body': 'ofensa', 'created_at': 500}
        previous = [{'id': 19 - i, 'sender_id': 7, 'body': f'p{i}', 'created_at': 400 - i, 'extra': 'x'} for i in range(7)]
        result = run_lambda(code, [{'var': {'target': target, 'previous_messages': previous,
                                            'target_conversation': {'user_low_id': 7, 'user_high_id': 9}}}])[0]
        self.assertEqual(result['message'], {'id': 20, 'sender_id': 9, 'body': 'ofensa', 'image_url': '', 'created_at': 500})
        self.assertEqual([m['id'] for m in result['previous']], [15, 16, 17, 18, 19])
        self.assertNotIn('extra', result['previous'][0])
        self.assertEqual(result['participants'], [7, 9])


if __name__ == '__main__':
    unittest.main()
