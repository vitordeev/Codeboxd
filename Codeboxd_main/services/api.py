"""Async Xano transport. No network calls or mandatory secrets at import time."""
import os
import asyncio
import math
import time
import weakref
from collections import deque
from contextlib import asynccontextmanager
from http.cookiejar import CookieJar, DefaultCookiePolicy
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()

_connection_clients: dict = {}
API_REQUEST_DEADLINE_SECONDS = 20
# O plano atual do Xano responde 429 (Retry-After: 20) a partir do 11º pedido em
# 20 s. Todo o tráfego sai deste processo (um worker no Render), então o ritmo é
# controlado aqui. XANO_RATE_LIMIT_PER_20S=0 desliga (plano sem limite).
RATE_LIMIT_WINDOW_SECONDS = 20
RATE_LIMIT_MAX_WAIT_SECONDS = 15
RATE_LIMIT_DEFAULT = 10
# Estado por event loop: o processo do Reflex tem um loop; cada teste assíncrono, o seu.
_rate_states: 'weakref.WeakKeyDictionary' = weakref.WeakKeyDictionary()


class _NoCookies(DefaultCookiePolicy):
    def set_ok(self, cookie, request):
        return False

    def return_ok(self, cookie, request):
        return False


def _new_api_client():
    # Identity belongs to each request, never to a pooled connection.
    return httpx.AsyncClient(timeout=httpx.Timeout(10, connect=3),
                             cookies=CookieJar(policy=_NoCookies()))


@asynccontextmanager
async def api_connection_pool():
    loop = asyncio.get_running_loop()
    if loop in _connection_clients:
        raise RuntimeError('API connection pool already active')
    async with _new_api_client() as client:
        _connection_clients[loop] = client
        try:
            yield
        finally:
            _connection_clients.pop(loop, None)


@asynccontextmanager
async def _api_client():
    client = _connection_clients.get(asyncio.get_running_loop())
    if client is not None and not client.is_closed:
        yield client
    else:
        async with _new_api_client() as client:
            yield client


class APIError(Exception):
    def __init__(self, message: str, status: int = 0, retry_after: int = 0, detail: str = ''):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after
        # Mensagem original do serviço (ex.: Xano), só para mapear casos conhecidos; não exibir.
        self.detail = detail


def retry_after_seconds(value: str) -> int:
    try:
        seconds = float(value)
        return max(1, math.ceil(seconds)) if math.isfinite(seconds) else 30
    except (ValueError, TypeError):
        try:
            deadline = parsedate_to_datetime(value)
            if deadline.tzinfo is None:
                deadline = deadline.replace(tzinfo=timezone.utc)
            return max(1, math.ceil((deadline - datetime.now(timezone.utc)).total_seconds()))
        except (ValueError, TypeError, OverflowError):
            return 30


def rate_limit_per_window() -> int:
    try:
        return max(0, int(os.getenv('XANO_RATE_LIMIT_PER_20S', str(RATE_LIMIT_DEFAULT)).strip()))
    except ValueError:
        return RATE_LIMIT_DEFAULT


def _now() -> float:
    return time.monotonic()


def _rate_state() -> dict:
    loop = asyncio.get_running_loop()
    state = _rate_states.get(loop)
    if state is None:
        state = _rate_states[loop] = {'slots': deque()}
    return state


def _limited_error(seconds: float) -> 'APIError':
    wait = max(1, math.ceil(seconds))
    return APIError(f'Muitas solicitações. Tente novamente em {wait} segundos.', 429, wait)


async def _reserve_slot() -> None:
    """Espera a vaga na janela deslizante ou falha localmente, sem chamar o provedor."""
    limit = rate_limit_per_window()
    if not limit:
        return
    now = _now()
    slots = _rate_state()['slots']
    while slots and slots[0] <= now - RATE_LIMIT_WINDOW_SECONDS:
        slots.popleft()
    at = now if len(slots) < limit else max(now, slots[-limit] + RATE_LIMIT_WINDOW_SECONDS)
    if at - now > RATE_LIMIT_MAX_WAIT_SECONDS:
        raise _limited_error(at - now)
    # Reserva sem await entre o cálculo e o registro: seguro entre corrotinas.
    slots.append(at)
    if at > now:
        await asyncio.sleep(at - now)


def base_url(group: str) -> str:
    key = {'auth': 'XANO_AUTH_URL', 'social': 'XANO_SOCIAL_URL', 'legacy': 'XANO_BASE_URL'}[group]
    url = os.getenv(key, '').strip().rstrip('/')
    if not url:
        raise APIError('Este serviço ainda não está disponível. Tente novamente mais tarde.')
    if not url.startswith(('https://', 'http://localhost', 'http://127.0.0.1')):
        raise APIError('Configuração de serviço inválida.')
    return url


async def request(method: str, path: str, *, group: str = 'social', token: str = '',
                  data: dict | None = None, params: dict | None = None) -> Any:
    if not path.startswith('/') or '://' in path or '..' in path:
        raise ValueError('Invalid API path')
    headers = {'Accept': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    try:
        async with asyncio.timeout(API_REQUEST_DEADLINE_SECONDS):
            async with _api_client() as client:
                for attempt in range(3):
                    await _reserve_slot()
                    response = await client.request(method, base_url(group) + path,
                                                    headers=headers, json=data, params=params)
                    # This legacy GET sends email and is not a safe read.
                    safe_read = (method.upper() in ('GET', 'HEAD')
                                 and not (group == 'auth' and path == '/reset/request-reset-link'))
                    if response.status_code != 429 or not safe_read or attempt == 2:
                        break
                    delay = retry_after_seconds(response.headers.get('Retry-After', ''))
                    if delay > 3:
                        break
                    await asyncio.sleep(delay)
    except TimeoutError as exc:
        raise APIError('O serviço excedeu o tempo limite. Tente novamente.', 408) from exc
    except httpx.RequestError as exc:
        raise APIError('Não foi possível conectar. Tente novamente em instantes.') from exc
    if response.is_error:
        if response.status_code == 429:
            wait = retry_after_seconds(response.headers.get('Retry-After', ''))
            raise APIError(f'Muitas solicitações. Tente novamente em {wait} segundos.', 429, wait)
        messages = {
            400: 'Confira os dados informados.', 401: 'Sua sessão expirou. Entre novamente.',
            403: 'Você não tem permissão para esta ação.', 404: 'Conteúdo não encontrado.',
            409: 'Este registro já existe.', 422: 'Confira os dados informados.',
            429: 'Muitas solicitações. Aguarde alguns instantes.',
        }
        try:
            body = response.json()
            detail = str(body.get('message', ''))[:200] if isinstance(body, dict) else ''
        except ValueError:
            detail = ''
        raise APIError(messages.get(response.status_code, 'Serviço indisponível. Tente novamente.'), response.status_code,
                       detail=detail)
    if response.status_code == 204 or not response.content:
        return None
    try:
        return response.json()
    except ValueError as exc:
        raise APIError('O serviço retornou uma resposta inválida.') from exc


def rows(value: Any) -> list[dict]:
    """Accept list and Xano paginated response without silently ignoring bad data."""
    if isinstance(value, dict):
        value = value.get('items')
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise APIError('O serviço retornou dados em formato inesperado.')
    return value
