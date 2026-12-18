"""Estado das mensagens privadas: caixa de entrada, conversa, composição e denúncia.

Todo o estado privado pertence a uma sessão (token + conta). Quando a sessão
muda ou se perde, caixa de entrada, histórico, rascunhos e operações pendentes
são apagados, e respostas que chegam depois disso são descartadas.
"""
import hashlib
import math
import time

import reflex as rx

from .session import SessionState
from ..services import messages as api
from ..services.api import APIError

EMPTY_CONVERSATION = {
    'id': '', 'other_user_id': '', 'other_status': 'active', 'other_display_name': '',
    'other_username': '', 'other_avatar_url': '', 'last_message_preview': '',
    'last_activity_at': '0', 'time_label': '', 'can_send': 'false', 'blocked_reason': '',
}
BLOCKED_REASONS = {
    'disabled': 'Esta conta está desativada. O histórico continua disponível, mas não é possível enviar mensagens.',
    'not_mutual': 'Vocês não se seguem mutuamente. O histórico continua disponível, mas novas mensagens estão bloqueadas.',
    'not_found': 'Este membro não está mais disponível.',
}
SCROLL_TO_END = ("(() => { const e = document.getElementById('message-history');"
                 " if (e) e.scrollTop = e.scrollHeight; })()")


class MessagesState(SessionState):
    inbox: list[dict[str, str]] = []
    inbox_loading: bool = False
    inbox_loaded: bool = False
    inbox_error: str = ''
    inbox_next_page: int = 0
    inbox_more_loading: bool = False

    active_conversation_id: str = ''
    conversation: dict[str, str] = dict(EMPTY_CONVERSATION)
    messages: list[dict[str, str]] = []
    history_loading: bool = False
    history_error: str = ''
    history_has_more: bool = False
    older_loading: bool = False
    older_error: str = ''

    draft: str = ''
    sending: bool = False
    send_error: str = ''
    send_status: str = ''

    opening_user: str = ''
    open_error: str = ''
    open_error_user: str = ''

    message_report_id: str = ''
    message_report_reason: str = 'spam'
    message_report_description: str = ''
    message_report_sending: bool = False
    message_report_error: str = ''
    message_report_notice: str = ''

    _owner: str = ''
    _generation: int = 0
    _conversation_generation: int = 0
    _cursor_ts: int = 0
    _cursor_id: int = 0
    _drafts: dict[str, str] = {}
    # Operação ainda não confirmada por conversa: {'key': ..., 'body': ...}.
    _pending: dict[str, dict[str, str]] = {}
    _send_retry_at: float = 0.0
    _report_retry_at: float = 0.0

    # ----- vars derivadas -------------------------------------------------
    @rx.var
    def draft_length(self) -> int:
        return len(api.normalize_body(self.draft))

    @rx.var
    def show_counter(self) -> bool:
        return len(self.draft) >= api.COUNTER_THRESHOLD

    @rx.var
    def can_send(self) -> bool:
        return self.conversation.get('can_send') == 'true'

    @rx.var
    def blocked_notice(self) -> str:
        if not self.conversation.get('id') or self.conversation.get('can_send') == 'true':
            return ''
        return BLOCKED_REASONS.get(self.conversation.get('blocked_reason', ''),
                                   'Não é possível enviar mensagens nesta conversa.')

    # ----- sessão ---------------------------------------------------------
    def _owner_key(self) -> str:
        token = self._token()
        if not token or self.user_id <= 0:
            return ''
        return hashlib.sha256(token.encode()).hexdigest()[:32] + ':' + str(self.user_id)

    def _clear_private(self):
        self._generation += 1
        self._conversation_generation += 1
        self.inbox = []; self.inbox_loading = False; self.inbox_loaded = False
        self.inbox_error = ''; self.inbox_next_page = 0; self.inbox_more_loading = False
        self.active_conversation_id = ''; self.conversation = dict(EMPTY_CONVERSATION)
        self.messages = []; self.history_loading = False; self.history_error = ''
        self.history_has_more = False; self.older_loading = False; self.older_error = ''
        self._cursor_ts = 0; self._cursor_id = 0
        self.draft = ''; self.sending = False; self.send_error = ''; self.send_status = ''
        self._drafts = {}; self._pending = {}; self._send_retry_at = 0.0
        self.opening_user = ''; self.open_error = ''; self.open_error_user = ''
        self._reset_message_report()
        self.message_report_notice = ''; self._report_retry_at = 0.0

    def _sync_owner(self) -> str:
        key = self._owner_key()
        if key != self._owner:
            self._clear_private()
            self._owner = key
        return key

    def _snapshot(self) -> tuple:
        return (self._owner_key(), self._generation)

    def _conversation_snapshot(self) -> tuple:
        return (self._owner_key(), self._generation, self._conversation_generation,
                self.active_conversation_id)

    def _still(self, snapshot: tuple) -> bool:
        if self._owner_key() != snapshot[0]:
            # A sessão mudou durante a espera: nada da resposta pode ser aplicado.
            self._sync_owner()
            return False
        if len(snapshot) == 2:
            return self._generation == snapshot[1]
        return snapshot == self._conversation_snapshot()

    def _lose_session(self):
        self._clear_session()
        self._clear_private()
        self._owner = ''
        return rx.redirect('/login')

    async def _require_member(self) -> bool:
        valid = await self._validate_navigation_session()
        if not valid and not (self.user_id > 0 and self._token()):
            self._clear_private()
            self._owner = ''
            return False
        # Falha transitória do serviço de autenticação não encerra a sessão;
        # o Xano continua autorizando cada leitura e envio.
        self._sync_owner()
        return True

    # ----- caixa de entrada -----------------------------------------------
    @rx.event
    async def load_inbox(self):
        self._sync_owner()
        if not await self._require_member():
            yield rx.redirect('/login')
            return
        self.inbox_loading = True
        self.inbox_error = ''
        yield
        snapshot = self._snapshot()
        try:
            page = await api.list_inbox(self._token(), 1)
        except APIError as exc:
            if not self._still(snapshot):
                return
            self.inbox_loading = False
            if exc.status == 401:
                yield self._lose_session()
                return
            self.inbox_error = str(exc) or 'Não foi possível carregar suas conversas.'
            return
        if not self._still(snapshot):
            return
        self.inbox = page['items']
        self.inbox_next_page = page['next_page']
        self.inbox_loading = False
        self.inbox_loaded = True

    @rx.event
    async def load_more_inbox(self):
        if self.inbox_more_loading or self.inbox_next_page <= 0:
            return
        self._sync_owner()
        page_number = self.inbox_next_page
        self.inbox_more_loading = True
        self.inbox_error = ''
        yield
        snapshot = self._snapshot()
        try:
            page = await api.list_inbox(self._token(), page_number)
        except APIError as exc:
            if not self._still(snapshot):
                return
            self.inbox_more_loading = False
            if exc.status == 401:
                yield self._lose_session()
                return
            self.inbox_error = str(exc)
            return
        if not self._still(snapshot):
            return
        known = {row['id'] for row in self.inbox}
        self.inbox = [*self.inbox, *[row for row in page['items'] if row['id'] not in known]]
        self.inbox_next_page = page['next_page']
        self.inbox_more_loading = False

    def _touch_inbox(self, conversation_id: str, message: dict[str, str]):
        current = next((row for row in self.inbox if row['id'] == conversation_id), None)
        if current is None:
            if self.conversation.get('id') != conversation_id:
                return
            current = dict(self.conversation)
        updated = {**current, 'last_message_preview': api.preview(message['body']),
                   'last_activity_at': message['created_at'], 'time_label': message['time_label']}
        self.inbox = [updated, *[row for row in self.inbox if row['id'] != conversation_id]]

    # ----- conversa -------------------------------------------------------
    def _enter_conversation(self, conversation_id: str):
        if conversation_id == self.active_conversation_id:
            return
        self._conversation_generation += 1
        self.active_conversation_id = conversation_id
        self.conversation = dict(EMPTY_CONVERSATION)
        self.messages = []
        self.history_has_more = False; self.history_error = ''
        self.older_loading = False; self.older_error = ''
        self._cursor_ts = 0; self._cursor_id = 0
        # O rascunho de cada conversa fica guardado enquanto a sessão durar.
        self.draft = self._drafts.get(conversation_id, '')
        self.sending = False; self.send_error = ''; self.send_status = ''
        self._reset_message_report()

    @rx.event
    async def load_conversation(self):
        identifier = self.router.url.path.rstrip('/').rsplit('/', 1)[-1]
        async for event in self._show_conversation(identifier):
            yield event

    @rx.event
    async def refresh_conversation(self):
        async for event in self._show_conversation(self.active_conversation_id, refresh=True):
            yield event

    async def _show_conversation(self, identifier: str, refresh: bool = False):
        self._sync_owner()
        if not str(identifier).isdecimal() or int(identifier) <= 0:
            self._enter_conversation('')
            self.history_error = 'Conversa inválida.'
            return
        if not await self._require_member():
            yield rx.redirect('/login')
            return
        identifier = str(int(identifier))
        self._enter_conversation(identifier)
        self.history_loading = True
        self.history_error = ''
        yield
        snapshot = self._conversation_snapshot()
        try:
            page = await api.fetch_history(self._token(), int(identifier), self.user_id)
        except APIError as exc:
            if not self._still(snapshot):
                return
            self.history_loading = False
            if exc.status == 401:
                yield self._lose_session()
                return
            if exc.status in (403, 404):
                self.messages = []
                self.conversation = dict(EMPTY_CONVERSATION)
                self.history_error = 'Esta conversa não está disponível para a sua conta.'
                return
            self.history_error = str(exc) or 'Não foi possível carregar a conversa.'
            return
        if not self._still(snapshot):
            return
        first_load = not self.messages
        self.conversation = page['conversation']
        self.messages = api.merge_messages(self.messages, page['items'])
        if first_load:
            self.history_has_more = page['has_more']
            self._cursor_ts = page['next_before_ts']
            self._cursor_id = page['next_before_id']
        self.history_loading = False
        if first_load or not refresh:
            yield rx.call_script(SCROLL_TO_END)

    @rx.event
    async def load_older(self):
        if self.older_loading or not self.history_has_more or not self.active_conversation_id:
            return
        self._sync_owner()
        self.older_loading = True
        self.older_error = ''
        yield
        snapshot = self._conversation_snapshot()
        try:
            page = await api.fetch_history(self._token(), int(self.active_conversation_id), self.user_id,
                                           before_ts=self._cursor_ts, before_id=self._cursor_id)
        except APIError as exc:
            if not self._still(snapshot):
                return
            self.older_loading = False
            if exc.status == 401:
                yield self._lose_session()
                return
            self.older_error = str(exc) or 'Não foi possível carregar mensagens anteriores.'
            return
        if not self._still(snapshot):
            return
        # A âncora de rolagem do navegador mantém a posição de leitura ao
        # inserir mensagens antigas acima (ver .message-history no CSS).
        self.messages = api.merge_messages(self.messages, page['items'])
        self.conversation = page['conversation']
        self.history_has_more = page['has_more']
        self._cursor_ts = page['next_before_ts']
        self._cursor_id = page['next_before_id']
        self.older_loading = False

    # ----- composição e envio ---------------------------------------------
    @rx.event
    def set_draft(self, value: str):
        if self.sending:
            return
        value = str(value or '')[:api.MAX_BODY_CHARS + 500]
        self.draft = value
        if self.active_conversation_id:
            self._drafts = {**self._drafts, self.active_conversation_id: value}
        self.send_error = ''

    @rx.event
    async def send(self, form: dict | None = None):
        conversation_id = self.active_conversation_id
        if self.sending or not conversation_id:
            return
        self._sync_owner()
        if self.user_id <= 0 or not self._token():
            yield self._lose_session()
            return
        if self.conversation.get('can_send') != 'true':
            self.send_error = self.blocked_notice or 'Não é possível enviar mensagens nesta conversa.'
            return
        remaining = math.ceil(self._send_retry_at - time.monotonic())
        if remaining > 0:
            self.send_error = f'Aguarde {remaining} segundos para enviar novamente. Seu rascunho foi mantido.'
            return
        if isinstance(form, dict) and isinstance(form.get('body'), str):
            self.draft = form['body'][:api.MAX_BODY_CHARS + 500]
            self._drafts = {**self._drafts, conversation_id: self.draft}
        body = api.normalize_body(self.draft)
        problem = api.body_error(body)
        if problem:
            self.send_error = problem
            return
        pending = self._pending.get(conversation_id)
        # Repetir o mesmo texto reaproveita a chave original; texto novo é outra operação.
        key = pending['key'] if pending and pending.get('body') == body else api.new_operation_key()
        self._pending = {**self._pending, conversation_id: {'key': key, 'body': body}}
        self.sending = True
        self.send_error = ''
        self.send_status = 'Enviando…'
        yield
        snapshot = self._snapshot()
        try:
            message = await api.send_message(self._token(), int(conversation_id), body, key, self.user_id)
        except APIError as exc:
            if not self._still(snapshot):
                return
            if self.active_conversation_id == conversation_id:
                self.sending = False
                self.send_status = ''
            if exc.status == 401:
                yield self._lose_session()
                return
            error = self._send_failure(conversation_id, key, exc)
            if self.active_conversation_id == conversation_id:
                self.send_error = error
            return
        if not self._still(snapshot):
            return
        self._confirm_sent(conversation_id, key, body, message)
        if self.active_conversation_id == conversation_id:
            self.sending = False
            self.send_status = 'Mensagem enviada.'
            yield rx.call_script(SCROLL_TO_END)

    def _drop_pending(self, conversation_id: str, key: str):
        if self._pending.get(conversation_id, {}).get('key') == key:
            self._pending = {k: v for k, v in self._pending.items() if k != conversation_id}

    def _send_failure(self, conversation_id: str, key: str, exc: APIError) -> str:
        if exc.status == 429:
            wait = max(1, exc.retry_after or 60)
            self._send_retry_at = time.monotonic() + wait
            return (f'Você atingiu o limite de 20 mensagens por minuto. Aguarde {wait} segundos. '
                    'Seu rascunho foi mantido.')
        if exc.status in (403, 404):
            self._drop_pending(conversation_id, key)
            if self.active_conversation_id == conversation_id:
                self.conversation = {**self.conversation, 'can_send': 'false'}
            return ('Não é possível enviar mensagens nesta conversa. O histórico continua disponível '
                    'e seu rascunho foi mantido.')
        if exc.status in (400, 409, 422):
            # Recusa definitiva: a próxima tentativa será uma nova operação.
            self._drop_pending(conversation_id, key)
            return ('A mensagem não foi aceita. Confira o texto (de 1 a 2000 caracteres); '
                    'seu rascunho foi mantido.')
        # Erro de rede, tempo esgotado ou falha do serviço: o envio pode ter
        # sido registrado. A chave fica guardada para repetir sem duplicar.
        return ('Não foi possível confirmar o envio. Seu rascunho foi mantido; tente novamente '
                'e a mensagem não será duplicada.')

    def _confirm_sent(self, conversation_id: str, key: str, body: str, message: dict[str, str]):
        self._drop_pending(conversation_id, key)
        if api.normalize_body(self._drafts.get(conversation_id, '')) == body:
            self._drafts = {k: v for k, v in self._drafts.items() if k != conversation_id}
            if self.active_conversation_id == conversation_id:
                self.draft = ''
        if self.active_conversation_id == conversation_id:
            self.messages = api.merge_messages(self.messages, [message])
            self.send_error = ''
        self._touch_inbox(conversation_id, message)

    # ----- iniciar a partir do perfil -------------------------------------
    @rx.event
    async def start_conversation(self, user_id: str):
        if self.opening_user:
            return
        uid = str(user_id or '').strip()
        if not uid.isdecimal() or int(uid) <= 0:
            self.open_error_user = uid
            self.open_error = 'Escolha um perfil válido.'
            return
        uid = str(int(uid))
        self._sync_owner()
        if self.user_id <= 0 or not self._token():
            yield rx.redirect('/login')
            return
        if uid == str(self.user_id):
            self.open_error_user = uid
            self.open_error = 'Você não pode conversar consigo mesmo.'
            return
        self.opening_user = uid
        self.open_error = ''
        self.open_error_user = ''
        yield
        snapshot = self._snapshot()
        try:
            result = await api.open_conversation(self._token(), int(uid))
        except APIError as exc:
            if not self._still(snapshot):
                return
            self.opening_user = ''
            if exc.status == 401:
                yield self._lose_session()
                return
            self.open_error_user = uid
            self.open_error = {
                400: 'Você não pode conversar consigo mesmo.',
                403: 'Para conversar, vocês precisam se seguir mutuamente e as duas contas devem estar ativas.',
                404: 'Membro não encontrado.',
            }.get(exc.status, str(exc) or 'Não foi possível abrir a conversa.')
            return
        if not self._still(snapshot):
            return
        self.opening_user = ''
        yield rx.redirect(f"/mensagens/{result['id']}")

    # ----- denúncia de mensagem -------------------------------------------
    def _reset_message_report(self):
        self.message_report_id = ''; self.message_report_reason = 'spam'
        self.message_report_description = ''; self.message_report_sending = False
        self.message_report_error = ''

    @rx.event
    def open_message_report(self, message_id: str):
        message = next((m for m in self.messages if m['id'] == str(message_id)), None)
        if message is None or message['mine'] == 'true':
            self.message_report_notice = 'Esta mensagem não pode ser denunciada.'
            return
        self._reset_message_report()
        self.message_report_notice = ''
        self.message_report_id = message['id']

    @rx.event
    def close_message_report(self):
        if not self.message_report_sending:
            self._reset_message_report()

    @rx.event
    def set_message_report_reason(self, value: str):
        if value in api.REPORT_REASONS:
            self.message_report_reason = value

    @rx.event
    def set_message_report_description(self, value: str):
        self.message_report_description = str(value or '')[:2000]

    @rx.event
    async def submit_message_report(self, form: dict | None = None):
        if self.message_report_sending or not self.message_report_id:
            return
        self._sync_owner()
        if self.user_id <= 0 or not self._token():
            yield self._lose_session()
            return
        remaining = math.ceil(self._report_retry_at - time.monotonic())
        if remaining > 0:
            self.message_report_error = f'Aguarde {remaining} segundos antes de tentar novamente.'
            return
        form = form if isinstance(form, dict) else {}
        reason = str(form.get('reason', self.message_report_reason))
        description = str(form.get('description', self.message_report_description) or '').strip()[:2000]
        self.message_report_description = description
        if reason not in api.REPORT_REASONS:
            self.message_report_error = 'Selecione um motivo válido.'
            return
        if not description:
            self.message_report_error = 'Escreva os detalhes da denúncia antes de enviar.'
            return
        self.message_report_reason = reason
        self.message_report_sending = True
        self.message_report_error = ''
        yield
        snapshot = self._conversation_snapshot()
        try:
            await api.report_message(self._token(), int(self.message_report_id), reason, description)
        except APIError as exc:
            if not self._still(snapshot):
                return
            self.message_report_sending = False
            if exc.status == 401:
                yield self._lose_session()
                return
            if exc.status == 429:
                wait = max(1, exc.retry_after or 30)
                self._report_retry_at = time.monotonic() + wait
                self.message_report_error = f'Muitas solicitações. Aguarde {wait} segundos. Seus dados foram mantidos.'
            elif exc.status == 404:
                self.message_report_error = 'Esta mensagem não está disponível para denúncia.'
            else:
                self.message_report_error = str(exc) or 'Não foi possível enviar a denúncia.'
            return
        if not self._still(snapshot):
            return
        self._reset_message_report()
        self.message_report_notice = 'Denúncia enviada para análise. A conversa não foi alterada.'
