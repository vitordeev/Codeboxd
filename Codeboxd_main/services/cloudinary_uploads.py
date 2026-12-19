"""Server-only Cloudinary transport for the gated external post-image flow."""
from dataclasses import dataclass, field
import hashlib
import hmac
import os
import re
import time
from urllib.parse import urlsplit
from urllib.parse import quote
import uuid

import httpx
import logging

from .api import APIError

MAX_BYTES = 5 * 1024 * 1024
MIMES = {'image/png': ('png', (b'\x89PNG\r\n\x1a\n',)),
         'image/jpeg': ('jpg', (b'\xff\xd8\xff',)),
         'image/gif': ('gif', (b'GIF87a', b'GIF89a')),
         'image/webp': ('webp', (b'RIFF',))}


@dataclass(frozen=True)
class CloudinaryConfig:
    cloud_name: str
    api_key: str = field(repr=False)
    api_secret: str = field(repr=False)


@dataclass(frozen=True)
class CloudinaryImage:
    secure_url: str
    public_id: str
    asset_id: str
    width: int
    height: int
    bytes: int
    format: str
    version: int
    signature: str = field(repr=False)


def upload_config() -> CloudinaryConfig:
    if os.getenv('CLOUDINARY_UPLOADS_ENABLED', 'false').strip().lower() != 'true':
        raise APIError('A hospedagem externa de imagens ainda não está ativada.')
    return provider_config()


def managed_upload_config(flag: str) -> CloudinaryConfig:
    """Load credentials for narrowly scoped profile/catalog image uploads."""
    # CLOUDINARY_UPLOADS_ENABLED também liga as fotos de mensagens (mesma flag dos posts).
    if flag not in ('CLOUDINARY_PROFILE_IMAGES_ENABLED', 'CLOUDINARY_MANUAL_COVERS_ENABLED',
                    'CLOUDINARY_UPLOADS_ENABLED'):
        raise APIError('A configuração da hospedagem de imagens é inválida.')
    if os.getenv(flag, 'false').strip().lower() != 'true':
        raise APIError('O envio de imagens para este recurso ainda não está ativado.')
    return provider_config()


logger = logging.getLogger(__name__)

# Lê no máximo 5 MB + 1 byte do arquivo recebido; as validações de tamanho recusam o excesso.
UPLOAD_READ_LIMIT = 5 * 1024 * 1024 + 1
UPLOAD_WINDOW_SECONDS = 600
UPLOAD_DEFAULT_PER_WINDOW = 20
_upload_history: dict[int, list[float]] = {}


def _upload_limit() -> int:
    try:
        return max(0, int(os.getenv('CLOUDINARY_UPLOADS_PER_10MIN', str(UPLOAD_DEFAULT_PER_WINDOW))))
    except ValueError:
        return UPLOAD_DEFAULT_PER_WINDOW


def _recent_uploads(owner_id: int) -> list[float]:
    cutoff = time.monotonic() - UPLOAD_WINDOW_SECONDS
    recent = [t for t in _upload_history.get(owner_id, []) if t > cutoff]
    _upload_history[owner_id] = recent
    return recent


def _check_upload_quota(owner_id: int) -> None:
    """Até N envios aceitos a cada 10 minutos por membro (processo único, sem Redis)."""
    limit = _upload_limit()
    if limit and len(_recent_uploads(owner_id)) >= limit:
        raise APIError('Você enviou muitas imagens em pouco tempo. Aguarde alguns minutos e tente novamente.', 429)


def _record_upload(owner_id: int) -> None:
    _recent_uploads(owner_id).append(time.monotonic())


def _log_rejection(response) -> None:
    """Registra no log do servidor por que o Cloudinary recusou (status e mensagem do
    provedor), sem credenciais, assinatura ou conteúdo, para diagnosticar o ambiente."""
    try:
        body = response.json()
        error = body.get('error') if isinstance(body, dict) else None
        message = str(error.get('message', '') if isinstance(error, dict) else (error or ''))[:160]
    except ValueError:
        message = ''
    message = re.sub(r'String to sign - .*', 'String to sign - [omitido]', message)
    logger.warning('cloudinary_upload_rejected status=%s message=%s', response.status_code, message)


def provider_config() -> CloudinaryConfig:
    """Private credentials for verification, including when new uploads are off."""
    cloud, key, secret = (os.getenv(name, '').strip() for name in
                          ('CLOUDINARY_CLOUD_NAME', 'CLOUDINARY_API_KEY', 'CLOUDINARY_API_SECRET'))
    if not cloud or not key or not secret or not re.fullmatch(r'[A-Za-z0-9_-]+', cloud):
        raise APIError('A configuração da hospedagem de imagens está incompleta.')
    return CloudinaryConfig(cloud, key, secret)


def _read_image(body, config, public_id):
    if not isinstance(body, dict):
        raise ValueError('Invalid response')
    url = body.get('secure_url', '')
    if not isinstance(url, str):
        raise ValueError('Invalid URL')
    parts = urlsplit(url)
    if (parts.scheme != 'https' or parts.netloc != 'res.cloudinary.com'
            or parts.path.split('/')[1:2] != [config.cloud_name] or parts.query or parts.fragment):
        raise ValueError('Invalid URL')
    if (body.get('public_id') != public_id or not isinstance(body.get('asset_id'), str)
            or not body['asset_id'] or body.get('resource_type') != 'image' or body.get('type') != 'upload'
            or body.get('format') not in ('png', 'jpg', 'jpeg', 'gif', 'webp')):
        raise ValueError('Invalid metadata')
    if any(type(body.get(k)) is not int or body[k] <= 0 for k in ('width', 'height', 'bytes')) or body['bytes'] > MAX_BYTES:
        raise ValueError('Invalid dimensions/size')
    version, signature = body.get('version'), body.get('signature')
    if type(version) is not int or version <= 0 or not isinstance(signature, str):
        raise ValueError('Invalid receipt')
    # Cloudinary signs public_id and version; other metadata is not covered.
    canonical = f'public_id={public_id}&version={version}' + config.api_secret
    valid = any(hmac.compare_digest(signature, algorithm(canonical.encode()).hexdigest())
                for algorithm in (hashlib.sha1, hashlib.sha256))
    if not valid:
        raise ValueError('Invalid receipt signature')
    expected = f'/{config.cloud_name}/image/upload/v{version}/{public_id}.{body["format"]}'
    if parts.path != expected:
        raise ValueError('URL does not identify uploaded asset')
    return CloudinaryImage(url, public_id, body['asset_id'], body['width'], body['height'], body['bytes'], body['format'], version, signature)


def post_image_payload(image: CloudinaryImage, *, owner_id: int) -> dict:
    """Server-side receipt only. Xano must independently verify it before saving.

    asset_id and arbitrary URLs are deliberately not accepted as persistence proof.
    This helper does not authorize a write, deletion, or compensate a failed save.
    """
    if (type(owner_id) is not int or owner_id <= 0 or not isinstance(image, CloudinaryImage)
            or not re.fullmatch(rf'codeboxd/posts/u{owner_id}/[a-f0-9]{{32}}', image.public_id)):
        raise APIError('A imagem não pertence a esta publicação.')
    config = upload_config()
    try:
        _read_image(dict(secure_url=image.secure_url, public_id=image.public_id,
            asset_id=image.asset_id, resource_type='image', type='upload', format=image.format,
            width=image.width, height=image.height, bytes=image.bytes, version=image.version,
            signature=image.signature), config, image.public_id)
    except (ValueError, TypeError, KeyError):
        raise APIError('O comprovante da imagem é inválido.') from None
    return {'image_provider': 'cloudinary', 'image_public_id': image.public_id,
            'image_version': image.version, 'image_signature': image.signature}


async def upload_post_image(*, owner_id: int, content: bytes, mime: str,
                            public_id: str | None = None) -> CloudinaryImage:
    """Caller must authorize the owner; this adapter only signs/uploads validated bytes."""
    config = upload_config()
    if type(owner_id) is not int or owner_id <= 0:
        raise APIError('Entre na sua conta antes de anexar uma imagem.')
    _check_upload_quota(owner_id)
    if not isinstance(content, bytes) or not 0 < len(content) <= MAX_BYTES:
        raise APIError('A imagem deve ter no máximo 5 MB.')
    kind = MIMES.get(mime)
    if not kind or not any(content.startswith(s) for s in kind[1]) or (mime == 'image/webp' and content[8:12] != b'WEBP'):
        raise APIError('Envie uma imagem PNG, JPG, WEBP ou GIF válida.')
    if public_id is not None and (not isinstance(public_id, str) or not re.fullmatch(
            rf'codeboxd/posts/u{owner_id}/[a-f0-9]{{32}}', public_id)):
        raise APIError('A reserva da imagem não pertence a esta publicação.')
    public_id = public_id or f'codeboxd/posts/u{owner_id}/{uuid.uuid4().hex}'
    params = {'overwrite': 'false', 'public_id': public_id, 'timestamp': str(int(time.time()))}
    canonical = '&'.join(f'{key}={params[key]}' for key in sorted(params))
    signature = hashlib.sha256((canonical + config.api_secret).encode()).hexdigest()
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(45, connect=5), follow_redirects=False) as client:
            response = await client.post(f'https://api.cloudinary.com/v1_1/{config.cloud_name}/image/upload',
                data={**params, 'api_key': config.api_key, 'signature': signature},
                files={'file': ('image.' + kind[0], content, mime)})
    except httpx.RequestError:
        raise APIError('Não foi possível enviar a imagem. Tente novamente.') from None
    if not response.is_success:
        _log_rejection(response)
        raise APIError('O serviço de imagens não aceitou o envio. Tente novamente mais tarde.')
    try:
        image = _read_image(response.json(), config, public_id)
    except (ValueError, TypeError, KeyError):
        raise APIError('O serviço de imagens retornou uma resposta inválida.') from None
    _record_upload(owner_id)
    return image


async def _upload_managed_image(*, flag: str, public_id: str, content: bytes, mime: str) -> CloudinaryImage:
    config = managed_upload_config(flag)
    if not isinstance(content, bytes) or not 0 < len(content) <= MAX_BYTES:
        raise APIError('A imagem deve ter no máximo 5 MB.')
    kind = MIMES.get(mime)
    if not kind or not any(content.startswith(signature) for signature in kind[1]) or (
            mime == 'image/webp' and content[8:12] != b'WEBP'):
        raise APIError('Envie uma imagem PNG, JPG, WEBP ou GIF válida.')
    if not re.fullmatch(r'codeboxd/(?:avatars|banners|manual-covers|messages)/[a-z0-9_-]+/[a-f0-9]{32}', public_id):
        raise APIError('A identidade da imagem não é válida.')
    params = {'overwrite': 'false', 'public_id': public_id, 'timestamp': str(int(time.time()))}
    canonical = '&'.join(f'{key}={params[key]}' for key in sorted(params))
    signature = hashlib.sha256((canonical + config.api_secret).encode()).hexdigest()
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(45, connect=5), follow_redirects=False) as client:
            response = await client.post(
                f'https://api.cloudinary.com/v1_1/{config.cloud_name}/image/upload',
                data={**params, 'api_key': config.api_key, 'signature': signature},
                files={'file': ('image.' + kind[0], content, mime)})
    except httpx.RequestError:
        raise APIError('Não foi possível enviar a imagem. Tente novamente.') from None
    if not response.is_success:
        _log_rejection(response)
        raise APIError('O serviço de imagens não aceitou o envio. Tente novamente mais tarde.')
    try:
        return _read_image(response.json(), config, public_id)
    except (ValueError, TypeError, KeyError):
        raise APIError('O serviço de imagens retornou uma resposta inválida.') from None


async def upload_profile_image(*, owner_id: int, content: bytes, mime: str) -> CloudinaryImage:
    if type(owner_id) is not int or owner_id <= 0:
        raise APIError('Entre na sua conta antes de enviar uma foto.')
    _check_upload_quota(owner_id)
    image = await _upload_managed_image(flag='CLOUDINARY_PROFILE_IMAGES_ENABLED',
        public_id=f'codeboxd/avatars/u{owner_id}/{uuid.uuid4().hex}', content=content, mime=mime)
    _record_upload(owner_id)
    return image


async def upload_profile_banner_image(*, owner_id: int, content: bytes, mime: str) -> CloudinaryImage:
    """Banner de perfil: mesmo flag e salvaguardas do avatar, em namespace próprio."""
    if type(owner_id) is not int or owner_id <= 0:
        raise APIError('Entre na sua conta antes de enviar um banner.')
    _check_upload_quota(owner_id)
    image = await _upload_managed_image(flag='CLOUDINARY_PROFILE_IMAGES_ENABLED',
        public_id=f'codeboxd/banners/u{owner_id}/{uuid.uuid4().hex}', content=content, mime=mime)
    _record_upload(owner_id)
    return image


async def upload_message_image(*, owner_id: int, content: bytes, mime: str) -> CloudinaryImage:
    """Foto de mensagem privada: namespace do remetente, ligada pela flag dos posts.

    O Xano só aceita a URL resultante se ela estiver em codeboxd/messages/u{remetente}.
    """
    if type(owner_id) is not int or owner_id <= 0:
        raise APIError('Entre na sua conta antes de enviar uma foto.')
    _check_upload_quota(owner_id)
    image = await _upload_managed_image(flag='CLOUDINARY_UPLOADS_ENABLED',
        public_id=f'codeboxd/messages/u{owner_id}/{uuid.uuid4().hex}', content=content, mime=mime)
    _record_upload(owner_id)
    return image


async def upload_manual_cover(*, admin_id: int, content: bytes, mime: str) -> CloudinaryImage:
    if type(admin_id) is not int or admin_id <= 0:
        raise APIError('Entre como administradora antes de enviar uma capa.')
    _check_upload_quota(admin_id)
    image = await _upload_managed_image(flag='CLOUDINARY_MANUAL_COVERS_ENABLED',
        public_id=f'codeboxd/manual-covers/u{admin_id}/{uuid.uuid4().hex}', content=content, mime=mime)
    _record_upload(admin_id)
    return image


async def verify_post_image(image: CloudinaryImage, *, owner_id: int,
                            public_id: str) -> CloudinaryImage:
    """Private independent provider lookup; never accepts a caller-supplied URL.

    The Xano commit endpoint still needs its own independent authorization and
    verification. This helper does not mark a reservation verified or attached.
    """
    config = provider_config()
    if (type(owner_id) is not int or owner_id <= 0 or not isinstance(public_id, str)
            or not re.fullmatch(rf'codeboxd/posts/u{owner_id}/[a-f0-9]{{32}}', public_id)
            or not isinstance(image, CloudinaryImage) or image.public_id != public_id):
        raise APIError('A imagem não pertence a esta reserva.')
    # Validate the signed receipt before consuming Admin API quota.
    try:
        _read_image(dict(secure_url=image.secure_url, public_id=image.public_id,
            asset_id=image.asset_id, resource_type='image', type='upload', format=image.format,
            width=image.width, height=image.height, bytes=image.bytes, version=image.version,
            signature=image.signature), config, public_id)
    except (ValueError, TypeError, KeyError):
        raise APIError('O comprovante da imagem é inválido.') from None
    resource = await _lookup_resource(config, public_id)
    try:
        # Admin API resource metadata is authenticated independently of the receipt.
        for name in ('public_id', 'asset_id', 'version', 'format', 'bytes', 'width', 'height'):
            value = resource.get(name)
            if type(value) is not type(getattr(image, name)) or value != getattr(image, name):
                raise ValueError('Resource changed')
        # Resource lookup does not necessarily return the upload response signature.
        checked = _read_image({**resource, 'signature': image.signature}, config, public_id)
        if checked != image:
            raise ValueError('Resource changed')
        return checked
    except (ValueError, TypeError, KeyError):
        raise APIError('A imagem verificada não corresponde à reserva. A operação continua pendente.') from None


async def _lookup_resource(config, public_id, *, allow_missing=False):
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(15, connect=5), follow_redirects=False) as client:
            response = await client.get(
                f'https://api.cloudinary.com/v1_1/{config.cloud_name}/resources/image/upload/'
                + quote(public_id, safe=''), auth=(config.api_key, config.api_secret))
    except httpx.RequestError:
        raise APIError('Não foi possível verificar a imagem. A operação continua pendente.') from None
    if response.status_code == 404 and allow_missing:
        return None
    if response.status_code == 429:
        raw_wait = response.headers.get('retry-after', '')
        wait = min(int(raw_wait), 3600) if raw_wait.isdigit() else 30
        raise APIError('A verificação de imagens está temporariamente limitada.', 429, max(1, wait))
    if not response.is_success:
        raise APIError('A imagem não pôde ser confirmada no provedor. A operação continua pendente.')
    try:
        resource = response.json()
        if not isinstance(resource, dict):
            raise ValueError('Invalid resource')
        return resource
    except (ValueError, TypeError):
        raise APIError('O provedor retornou dados incompletos. A operação continua pendente.') from None


async def recover_post_image(*, owner_id: int, public_id: str) -> CloudinaryImage | None:
    """Reconcile one known reserved identity using an authenticated GET, never upload."""
    config = provider_config()
    if (type(owner_id) is not int or owner_id <= 0 or not isinstance(public_id, str)
            or not re.fullmatch(rf'codeboxd/posts/u{owner_id}/[a-f0-9]{{32}}', public_id)):
        raise APIError('A imagem não pertence a esta reserva.')
    resource = await _lookup_resource(config, public_id, allow_missing=True)
    if resource is None:
        return None
    try:
        version = resource.get('version')
        if type(version) is not int or version <= 0:
            raise ValueError('Invalid version')
        signature = hashlib.sha256((f'public_id={public_id}&version={version}' + config.api_secret).encode()).hexdigest()
        return _read_image({**resource, 'signature': signature}, config, public_id)
    except (ValueError, TypeError, KeyError):
        raise APIError('A imagem ainda não pôde ser conciliada. A operação continua pendente.') from None


async def destroy_cleanup_candidate(candidate: dict) -> str:
    """Verify an exact orphan in Cloudinary, then issue one signed destroy call.

    Any lookup, transport, or ambiguous provider response raises APIError so the
    caller can persist an uncertain outcome. This function never retries.
    """
    config = provider_config()
    if not isinstance(candidate, dict):
        raise APIError('O candidato de limpeza é inválido.')
    owner_id = candidate.get('owner_id')
    public_id = candidate.get('public_id')
    if (candidate.get('cloud') != config.cloud_name or type(owner_id) is not int
            or owner_id <= 0 or not isinstance(public_id, str)
            or not re.fullmatch(rf'codeboxd/posts/u{owner_id}/[a-f0-9]{{32}}', public_id)):
        raise APIError('A identidade do candidato não corresponde ao Cloudinary configurado.')

    # Reconciliation candidates may come from an interrupted upload whose
    # provider metadata was never committed to the journal. The reserved,
    # owner-scoped public_id is still authoritative; a 404 means the orphan
    # is already absent and must not trigger a destroy write.
    resource = await _lookup_resource(config, public_id, allow_missing=True)
    if resource is None:
        return 'absent'
    expected = {
        'public_id': public_id,
        'asset_id': candidate.get('asset_id'),
        'version': candidate.get('version'),
        'format': candidate.get('format'),
        'bytes': candidate.get('bytes'),
        'width': candidate.get('width'),
        'height': candidate.get('height'),
        'resource_type': 'image',
        'type': 'upload',
    }
    if any(value is not None and (type(resource.get(key)) is not type(value) or resource.get(key) != value)
           for key, value in expected.items()):
        raise APIError('O asset no Cloudinary mudou desde a prévia aprovada.')
    try:
        version = resource.get('version')
        if type(version) is not int or version <= 0:
            raise ValueError('Invalid version')
        signature = hashlib.sha256(
            (f'public_id={public_id}&version={version}' + config.api_secret).encode()).hexdigest()
        verified = _read_image({**resource, 'signature': signature}, config, public_id)
    except (ValueError, TypeError, KeyError):
        raise APIError('Os metadados do asset não passaram na verificação.') from None
    if candidate.get('asset_id') is not None and verified.asset_id != candidate['asset_id']:
        raise APIError('O asset no Cloudinary mudou desde a prévia aprovada.')

    timestamp = str(int(time.time()))
    canonical = f'public_id={public_id}&timestamp={timestamp}' + config.api_secret
    signature = hashlib.sha1(canonical.encode()).hexdigest()
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(20, connect=5),
                                     follow_redirects=False) as client:
            response = await client.post(
                f'https://api.cloudinary.com/v1_1/{config.cloud_name}/image/destroy',
                data={'public_id': public_id, 'timestamp': timestamp,
                      'api_key': config.api_key, 'signature': signature})
    except httpx.RequestError:
        raise APIError('Resultado incerto da limpeza no provedor; requer reconciliação.') from None
    try:
        body = response.json()
    except ValueError:
        body = None
    if response.is_success and isinstance(body, dict) and body.get('result') == 'ok':
        return 'deleted'
    raise APIError('Resultado incerto da limpeza no provedor; requer reconciliação.')
