"""Cliente das mensagens privadas no Xano e regras locais equivalentes às do servidor.

Nenhuma chamada de rede acontece na importação. O remetente nunca é enviado:
o Xano o deriva da sessão.
"""
import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from .api import APIError, request

MAX_BODY_CHARS = 2000
COUNTER_THRESHOLD = 1800
HISTORY_PAGE_SIZE = 30
INBOX_PAGE_SIZE = 20
REPORT_REASONS = ('spam', 'harassment', 'inappropriate', 'other')
_OPERATION_KEY = re.compile(r'^[A-Za-z0-9_-]{16,64}$')
# Fotos de mensagens: só URLs Cloudinary do namespace codeboxd/messages (o Xano
# confere também o remetente). Qualquer outra URL é descartada na exibição.
_MESSAGE_IMAGE_URL = re.compile(
    r'^https://res\.cloudinary\.com/[A-Za-z0-9_-]+/image/upload/v[1-9][0-9]*/codeboxd/messages/'
    r'u[1-9][0-9]*/[a-f0-9]{32}\.(?:png|jpg|jpeg|gif|webp)$')
PHOTO_PREVIEW = '\U0001F4F7 Foto'
# Brasil não tem horário de verão desde 2019; evita depender de tzdata no Windows.
_BRASILIA = timezone(timedelta(hours=-3))


def normalize_body(text: Any) -> str:
    """Mesma normalização do Xano: \\r\\n vira \\n e as pontas são aparadas."""
    if not isinstance(text, str):
        return ''
    return text.replace('\r\n', '\n').replace('\r', '\n').strip()


def body_error(text: str, has_image: bool = False) -> str:
    """Texto vazio só é aceito quando a mensagem leva uma foto (legenda opcional)."""
    size = len(text)
    if size < 1 and not has_image:
        return 'Escreva uma mensagem ou anexe uma foto antes de enviar.'
    if size > MAX_BODY_CHARS:
        return f'A mensagem pode ter no máximo {MAX_BODY_CHARS} caracteres.'
    return ''


def new_operation_key() -> str:
    return secrets.token_hex(16)


def valid_operation_key(key: str) -> bool:
    return isinstance(key, str) and _OPERATION_KEY.fullmatch(key) is not None


def _positive_int(value: Any) -> int:
    if isinstance(value, bool):
        raise APIError('O serviço retornou dados em formato inesperado.')
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise APIError('O serviço retornou dados em formato inesperado.') from exc
    if number <= 0:
        raise APIError('O serviço retornou dados em formato inesperado.')
    return number


def _timestamp(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise APIError('O serviço retornou dados em formato inesperado.')
    return int(value)


def time_label(timestamp_ms: int) -> str:
    if timestamp_ms <= 0:
        return ''
    moment = datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc).astimezone(_BRASILIA)
    return moment.strftime('%d/%m/%Y %H:%M')


def safe_image_url(value: Any) -> str:
    return value if isinstance(value, str) and _MESSAGE_IMAGE_URL.fullmatch(value) else ''


def _dimension(value: Any) -> str:
    return str(value) if type(value) is int and 0 < value <= 20000 else ''


def present_message(row: Any, viewer_id: int) -> dict[str, str]:
    if not isinstance(row, dict):
        raise APIError('O serviço retornou dados em formato inesperado.')
    message_id = _positive_int(row.get('id'))
    sender_id = _positive_int(row.get('sender_id'))
    created_at = _timestamp(row.get('created_at'))
    body = row.get('body')
    image_url = safe_image_url(row.get('image_url'))
    # Mensagem só com foto pode vir com texto vazio ou nulo.
    if body is None and image_url:
        body = ''
    if not isinstance(body, str):
        raise APIError('O serviço retornou dados em formato inesperado.')
    width = _dimension(row.get('image_width')) if image_url else ''
    height = _dimension(row.get('image_height')) if image_url else ''
    return {
        'id': str(message_id), 'sender_id': str(sender_id), 'body': body,
        'image_url': image_url, 'image_width': width, 'image_height': height,
        # Proporção conhecida reserva o espaço da foto antes de carregar.
        'image_ratio': f'{width} / {height}' if width and height else '',
        'created_at': str(created_at), 'time_label': time_label(created_at),
        'hour_label': time_label(created_at)[-5:],
        'mine': 'true' if sender_id == viewer_id else 'false',
    }


def present_conversation(row: Any) -> dict[str, str]:
    if not isinstance(row, dict):
        raise APIError('O serviço retornou dados em formato inesperado.')
    disabled = row.get('other_status') == 'disabled'
    activity = row.get('last_activity_at') or 0
    activity = _timestamp(activity) if activity else 0
    return {
        'id': str(_positive_int(row.get('id'))),
        'other_user_id': str(_positive_int(row.get('other_user_id'))),
        'other_status': 'disabled' if disabled else 'active',
        'other_display_name': 'Conta desativada' if disabled else str(row.get('other_display_name') or 'Membro')[:80],
        'other_username': '' if disabled else str(row.get('other_username') or '')[:30],
        'other_avatar_url': '' if disabled else str(row.get('other_avatar_url') or '')[:500],
        'last_message_preview': str(row.get('last_message_preview') or '')[:140],
        'last_activity_at': str(activity),
        'time_label': time_label(activity),
        'can_send': 'true' if row.get('can_send') is True and not disabled else 'false',
        'blocked_reason': str(row.get('blocked_reason') or '')[:20],
    }


def _order(message: dict[str, str]) -> tuple[int, int]:
    return int(message['created_at']), int(message['id'])


def merge_messages(current: list[dict[str, str]], incoming: list[dict[str, str]]) -> list[dict[str, str]]:
    """Une páginas e mensagens confirmadas por ID, em ordem (timestamp, id), sem duplicatas."""
    by_id = {message['id']: message for message in current}
    for message in incoming:
        by_id[message['id']] = message
    return sorted(by_id.values(), key=_order)


def preview(body: str, has_image: bool = False) -> str:
    """Mesma prévia do Xano: foto vira "📷 Foto" (ou "📷 legenda")."""
    text = re.sub(r'\s+', ' ', body).strip()
    if has_image:
        return ('\U0001F4F7 ' + text)[:140] if text else PHOTO_PREVIEW
    return text[:140]


async def open_conversation(token: str, user_id: int) -> dict:
    result = await request('POST', '/conversations', token=token, data={'user_id': user_id})
    if not isinstance(result, dict):
        raise APIError('O serviço retornou dados em formato inesperado.')
    return {'id': _positive_int(result.get('id')), 'created': result.get('created') is True}


async def list_inbox(token: str, page: int = 1, per_page: int = INBOX_PAGE_SIZE) -> dict:
    result = await request('GET', '/conversations', token=token,
                           params={'page': page, 'per_page': per_page})
    if not isinstance(result, dict) or not isinstance(result.get('items'), list):
        raise APIError('O serviço retornou dados em formato inesperado.')
    next_page = result.get('next_page')
    return {'items': [present_conversation(row) for row in result['items']],
            'next_page': next_page if isinstance(next_page, int) and next_page > page else 0}


async def fetch_history(token: str, conversation_id: int, viewer_id: int, *,
                        before_ts: int = 0, before_id: int = 0,
                        per_page: int = HISTORY_PAGE_SIZE) -> dict:
    params = {'per_page': per_page}
    if before_id:
        params.update(before_ts=before_ts, before_id=before_id)
    result = await request('GET', f'/conversations/{int(conversation_id)}/messages',
                           token=token, params=params)
    if not isinstance(result, dict) or not isinstance(result.get('items'), list):
        raise APIError('O serviço retornou dados em formato inesperado.')
    header = present_conversation(result.get('conversation'))
    if header['id'] != str(conversation_id):
        raise APIError('O serviço retornou dados em formato inesperado.')
    has_more = result.get('has_more') is True
    return {
        'conversation': header,
        'items': [present_message(row, viewer_id) for row in result['items']],
        'has_more': has_more,
        'next_before_ts': _timestamp(result.get('next_before_ts') or 0) if has_more else 0,
        'next_before_id': int(result.get('next_before_id') or 0) if has_more else 0,
    }


async def send_message(token: str, conversation_id: int, body: str, operation_key: str,
                       viewer_id: int, image: dict | None = None) -> dict[str, str]:
    """Envia texto e, opcionalmente, a foto já hospedada: {'url', 'width', 'height'}."""
    if not valid_operation_key(operation_key):
        raise ValueError('Invalid operation key')
    data = {'body': body, 'operation_key': operation_key}
    if image:
        if not safe_image_url(image.get('url')):
            raise ValueError('Invalid image URL')
        data.update(image_url=image['url'], image_width=int(image.get('width') or 0),
                    image_height=int(image.get('height') or 0))
    result = await request('POST', f'/conversations/{int(conversation_id)}/messages', token=token,
                           data=data)
    message = present_message(result, viewer_id)
    if (str(result.get('conversation_id')) != str(conversation_id)
            or message['sender_id'] != str(viewer_id)
            or message['image_url'] != (image['url'] if image else '')):
        raise APIError('O serviço retornou dados em formato inesperado.')
    return message


async def report_message(token: str, message_id: int, reason: str, description: str) -> Any:
    # O contexto é montado pelo Xano a partir do registro persistido.
    return await request('POST', '/reports', token=token, data={
        'target_type': 'message', 'target_id': str(int(message_id)),
        'reason': reason, 'description': description})
