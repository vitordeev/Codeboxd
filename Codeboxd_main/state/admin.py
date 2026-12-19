"""State for the protected administration dashboard."""
from datetime import datetime
import asyncio
import json
import logging
import uuid
from pathlib import Path
import reflex as rx

from .session import SessionState
from ..services.api import APIError, request
from ..services import catalog
from ..services.cloudinary_uploads import UPLOAD_READ_LIMIT, upload_manual_cover

logger = logging.getLogger(__name__)
ADMIN_CATALOG_LOAD_DEADLINE_SECONDS = 55
ADMIN_CATALOG_ENRICHMENT_DEADLINE_SECONDS = 25


class AdminState(SessionState):
    dashboard_loading: bool = False
    dashboard_error: str = ''
    dashboard_updated_at: str = ''
    dashboard_stats: dict[str, str] = {
        'users_total': '—',
        'posts_total': '—',
        'media_total': '—',
        'reports_pending': '—',
    }
    recent_posts: list[dict[str, str]] = []
    pending_reports: list[dict[str, str]] = []
    users_loading: bool = False
    users_error: str = ''
    users_notice: str = ''
    users_query: str = ''
    users_status_filter: str = ''
    users_role_filter: str = ''
    users_page: int = 1
    users_total: int = 0
    users_next_page: int = 0
    users_loaded: bool = False
    users: list[dict[str, str]] = []
    user_details_id: str = ''
    user_action_id: str = ''
    user_action_status: str = ''
    user_action_reason: str = ''
    user_action_loading: bool = False
    catalog_type: str = 'movie'
    catalog_loading: bool = False
    catalog_error: str = ''
    catalog_notice: str = ''
    catalog_query: str = ''
    catalog_page: int = 1
    catalog_total: int = 0
    catalog_next_page: int = 0
    catalog_items: list[dict[str, str]] = []
    catalog_external_notice: str = ''
    catalog_create_loading: bool = False
    catalog_create_source: str = 'tmdb'
    catalog_create_cover_filename: str = ''
    catalog_edit_manual: bool = False
    catalog_edit_cover_filename: str = ''
    _catalog_cover_path: str = ''
    _catalog_cover_mime: str = ''
    _catalog_cover_mode: str = ''
    _catalog_cover_uploaded_url: str = ''
    catalog_edit_id: str = ''
    catalog_edit_title: str = ''
    catalog_edit_description: str = ''
    catalog_edit_cover: str = ''
    catalog_edit_year: str = ''
    catalog_edit_loading: bool = False
    catalog_delete_id: str = ''
    catalog_delete_title: str = ''
    catalog_delete_loading: bool = False
    reports_loading: bool = False
    reports_error: str = ''
    reports_notice: str = ''
    reports_status_filter: str = 'pending'
    reports_type_filter: str = ''
    reports_reason_filter: str = ''
    reports_page: int = 1
    reports_total: int = 0
    reports_next_page: int = 0
    reports: list[dict[str, str]] = []
    report_review_id: str = ''
    report_review_status: str = ''
    report_review_decision: str = ''
    report_review_loading: bool = False
    report_removal_id: str = ''
    report_removal_type: str = ''
    report_removal_target_id: str = ''
    report_removal_decision: str = ''
    report_removal_loading: bool = False
    admin_identity_open: bool = False
    admin_identity_loading: bool = False
    admin_identity_loaded: bool = False
    admin_identity_error: str = ''
    admin_display_name: str = ''
    admin_username: str = ''
    admin_avatar_url: str = ''
    admin_avatar_failed: bool = False
    failed_catalog_covers: list[str] = []
    _admin_identity_token: str = ''

    @rx.var
    def admin_initials(self) -> str:
        label = (self.admin_display_name or self.admin_username or self.user_name or 'A').strip()
        initials = ''.join(part[0] for part in label.split()[:2])
        return (initials or 'A').upper()

    @rx.var
    def admin_role_label(self) -> str:
        return 'Administrador' if self.user_role == 'admin' else self.user_role

    @rx.event
    def admin_avatar_load_failed(self):
        self.admin_avatar_failed = True

    @rx.event
    def catalog_cover_load_failed(self, url: str):
        if url and url not in self.failed_catalog_covers:
            self.failed_catalog_covers = [*self.failed_catalog_covers, url]

    @rx.event
    async def toggle_admin_identity(self):
        if self.admin_identity_open:
            self.admin_identity_open = False
            return
        self.admin_identity_open = True
        # The profile photo may have changed elsewhere in the site while this
        # session stayed active; refresh identity on each menu opening.
        async for event in self._load_admin_identity(force=True):
            if event is not None:
                yield event

    @rx.event
    async def retry_admin_identity(self):
        async for event in self._load_admin_identity(force=True):
            if event is not None:
                yield event

    async def _load_admin_identity(self, force: bool = False, session_validated: bool = False):
        token = self._token()
        if not token:
            self.admin_identity_open = False
            yield rx.redirect('/admin/login')
            return
        if self._admin_identity_token != token:
            self.admin_identity_loaded = False
            self.admin_display_name = ''
            self.admin_username = ''
            self.admin_avatar_url = ''
            self.admin_identity_error = ''
        if self.admin_identity_loaded and not force:
            return
        self.admin_identity_loading = True
        self.admin_identity_error = ''
        yield
        try:
            if not session_validated and not await self._validate_session():
                self.admin_identity_open = False
                if not self._token():
                    yield rx.redirect('/admin/login')
                return
            if not self.is_admin:
                self.admin_identity_open = False
                yield rx.redirect('/')
                return
            # Match the public profile page's endpoint, nested response shape,
            # and URL handling so both surfaces display the same saved avatar.
            result = await request('GET', f'/profiles/{self.user_id}', group='social', token=token)
            if self._token() != token:
                return
            profile = result.get('profile') if isinstance(result, dict) else None
            if not isinstance(profile, dict) or str(profile.get('user_id') or '') != str(self.user_id):
                raise APIError('O perfil retornado não corresponde à sessão atual.')
            self.admin_display_name = str(profile.get('display_name') or '').strip()[:80]
            self.admin_username = str(profile.get('username') or self.user_name).strip()[:30]
            self.admin_avatar_url = str(profile.get('avatar_url') or '').strip()
            self.admin_avatar_failed = False
            self.admin_identity_loaded = True
            self._admin_identity_token = token
        except APIError as exc:
            if self._token() != token:
                return
            if exc.status in (401, 403):
                self._clear_session()
                self.admin_identity_open = False
                yield rx.redirect('/admin/login' if exc.status == 401 else '/')
                return
            self.admin_identity_error = 'Could not load the profile photo and display name.'
            self.admin_identity_loaded = True
            self._admin_identity_token = token
        finally:
            self.admin_identity_loading = False

    @rx.event
    def logout(self):
        self.admin_identity_open = False
        self.admin_identity_loaded = False
        self.admin_identity_error = ''
        self.admin_display_name = ''
        self.admin_username = ''
        self.admin_avatar_url = ''
        self._admin_identity_token = ''
        self._clear_session()
        return rx.redirect('/login', replace=True)

    def _action_is_current(self, token: str, fields: dict) -> bool:
        return token == self._token() and all(
            getattr(self, name) == value for name, value in fields.items()
        )

    async def _require_admin(self, section: str = 'users', load_identity: bool = True):
        if not self._token():
            return rx.redirect('/admin/login')
        if not await self._validate_session():
            if not self._token():
                return rx.redirect('/admin/login')
            message = self.error_message or 'Não foi possível verificar sua sessão. Tente novamente.'
            if section == 'catalog':
                self.catalog_error = message
            elif section == 'reports':
                self.reports_error = message
            else:
                self.users_error = message
            return False
        if not self.is_admin:
            return rx.redirect('/')
        if load_identity:
            async for event in self._load_admin_identity(session_validated=True):
                if event is not None:
                    return event
        return True

    def _user_params(self) -> dict[str, str | int]:
        query = self.users_query.strip()
        params: dict[str, str | int] = {
            'search': query,
            'page': self.users_page,
            'per_page': 25,
            'account_status': self.users_status_filter,
            'role': self.users_role_filter,
        }
        if query.isdecimal():
            params['user_id'] = int(query)
        return params

    async def _fetch_users(self):
        result = await request('GET', '/admin/users', group='social', token=self._token(), params=self._user_params())
        if not isinstance(result, dict) or not isinstance(result.get('items'), list):
            raise APIError('O serviço retornou usuários em formato inesperado.')
        if any(not isinstance(item, dict) for item in result['items']):
            raise APIError('O serviço retornou usuários em formato inesperado.')
        if not isinstance(result.get('total'), int) or not isinstance(result.get('page'), int):
            raise APIError('O serviço não retornou os dados de paginação dos usuários.')
        self.users = [
            {
                'id': str(item.get('id') or ''),
                'username': str(item.get('username') or ''),
                'name': str(item.get('name') or ''),
                'role': str(item.get('role') or 'member'),
                'account_status': str(item.get('account_status') or 'active'),
                'created_at': str(item.get('created_at') or ''),
            }
            for item in result['items']
        ]
        self.users_total = result['total']
        self.users_page = result['page']
        self.users_next_page = result.get('next_page') or 0

    @rx.event
    async def guard_users_page(self):
        async for event in self._load_users():
            if event is not None:
                yield event

    async def _load_users(self):
        if self.users_loading:
            return
        self.users_loading = True
        self.users_error = ''
        yield
        try:
            allowed = await self._require_admin()
            if allowed is not True:
                if allowed is not False:
                    yield allowed
                return
            await self._fetch_users()
            self.users_loaded = True
        except APIError as exc:
            self.users_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.users_loading = False

    @rx.event
    async def search_users(self, form: dict):
        if self.users_loading:
            return
        self.users_query = str(form.get('search', '')).strip()[:80]
        self.users_status_filter = str(form.get('account_status', '')).strip()
        self.users_role_filter = str(form.get('role', '')).strip()
        self.users_page = 1
        self.users_error = ''
        self.users_notice = ''
        async for event in self._load_users():
            if event is not None:
                yield event

    @rx.event
    def toggle_user_details(self, user_id: str):
        self.user_details_id = '' if self.user_details_id == user_id else user_id

    @rx.event
    async def change_users_page(self, page: int):
        if self.users_loading or page < 1 or page == self.users_page:
            return
        self.users_page = page
        async for event in self._load_users():
            if event is not None:
                yield event

    @rx.event
    def open_user_status_dialog(self, user_id: str, status: str):
        if status not in ('active', 'disabled'):
            return
        self.user_action_id = user_id
        self.user_action_status = status
        self.user_action_reason = ''

    @rx.event
    def close_user_status_dialog(self):
        self.user_action_id = ''
        self.user_action_status = ''
        self.user_action_reason = ''

    @rx.event
    def set_user_action_reason(self, value: str):
        self.user_action_reason = value[:500]

    @rx.event
    async def confirm_user_status_change(self):
        if self.user_action_loading or not self.user_action_id or self.user_action_status not in ('active', 'disabled'):
            return
        token = self._token()
        fields = {name: getattr(self, name) for name in (
            'user_action_id', 'user_action_status', 'user_action_reason')}
        self.user_action_loading = True
        self.users_error = ''
        self.users_notice = ''
        yield
        try:
            allowed = await self._require_admin()
            if allowed is not True:
                if allowed is not False and (token == self._token() or not self._token()):
                    yield allowed
                return
            if not self._action_is_current(token, fields):
                return
            await request(
                'PUT', f'/admin/users/{fields["user_action_id"]}/status', group='social', token=token,
                data={'account_status': fields['user_action_status'], 'reason': fields['user_action_reason'].strip()},
            )
            if not self._action_is_current(token, fields):
                return
            self.users_notice = 'Estado da conta atualizado e ação registrada.'
            self.close_user_status_dialog()
            fields = {name: getattr(self, name) for name in fields}
            await self._fetch_users()
        except APIError as exc:
            if not self._action_is_current(token, fields):
                return
            self.users_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.user_action_loading = False

    async def _fetch_catalog(self):
        per_page = 35
        result = await request(
            'GET', '/admin/catalog', group='social', token=self._token(),
            params={'media_type': self.catalog_type, 'search': self.catalog_query,
                    'page': self.catalog_page, 'per_page': per_page},
        )
        if not isinstance(result, dict) or not isinstance(result.get('items'), list):
            raise APIError('O serviço retornou o catálogo em formato inesperado.')
        if any(not isinstance(item, dict) for item in result['items']):
            raise APIError('O serviço retornou o catálogo em formato inesperado.')
        if not isinstance(result.get('total'), int) or not isinstance(result.get('page'), int):
            raise APIError('O serviço não retornou os dados de paginação do catálogo.')
        stored_items = [
            {
                'id': str(item.get('id') or ''),
                'identity_key': str(item.get('identity_key') or ''),
                'external_source': str(item.get('external_source') or ''),
                'external_id': str(item.get('external_id') or ''),
                'media_type': str(item.get('media_type') or ''),
                'title': str(item.get('title') or ''),
                'description': str(item.get('description') or ''),
                'cover_url': str(item.get('cover_url') or ''),
                'year': str(item.get('year') or ''),
            }
            for item in result['items']
        ]
        items = list(stored_items)
        # Publish Xano rows before optional provider enrichment so a slow
        # supplement cannot hide records that have already been fetched.
        self.catalog_items = list(stored_items)
        self.catalog_total = result['total']
        self.catalog_page = result['page']
        self.catalog_next_page = result.get('next_page') or 0
        self.catalog_external_notice = ''
        kind = self.catalog_type
        if kind in ('series', 'anime', 'book') and result['page'] == 1 and len(items) < 35:
            known = {item['identity_key'] for item in items if item['identity_key']}
            known_external = {
                (item['external_source'], item['media_type'], item['external_id'])
                for item in items if item['external_source'] and item['external_id']
            }
            pages = 2 if kind == 'series' else 3
            try:
                async with asyncio.timeout(ADMIN_CATALOG_ENRICHMENT_DEADLINE_SECONDS):
                    for provider_page in range(1, pages + 1):
                        candidates = await catalog.search_one(self.catalog_query, kind, provider_page)
                        if not candidates:
                            break
                        for candidate in candidates:
                            if not isinstance(candidate, dict) or candidate.get('media_type') != kind:
                                continue
                            source = str(candidate.get('external_source') or '').strip()
                            external_id = str(candidate.get('external_id') or '').strip()
                            identity_key = str(candidate.get('identity_key') or f'{source}:{kind}:{external_id}')
                            title = str(candidate.get('title') or '').strip()
                            external_identity = (source, kind, external_id)
                            if (not source or not external_id or not title or identity_key in known
                                    or external_identity in known_external):
                                continue
                            known.add(identity_key)
                            known_external.add(external_identity)
                            items.append({
                                'id': '',
                                'identity_key': identity_key,
                                'external_source': source,
                                'external_id': external_id,
                                'media_type': kind,
                                'title': title,
                                'description': str(candidate.get('description') or ''),
                                'cover_url': catalog.safe_url(candidate.get('cover_url')) or '',
                                'year': str(candidate.get('year') or ''),
                            })
                            if len(items) >= 35:
                                break
                        if len(items) >= 35:
                            break
            except APIError as exc:
                provider_name = {'series': 'TMDB', 'anime': 'Kitsu', 'book': 'Open Library'}.get(kind, 'Fonte externa')
                self.catalog_external_notice = (
                    f'{provider_name}: {exc} Os registros cadastrados e resultados já recebidos continuam disponíveis.'
                )
            except Exception as exc:
                provider_name = {'series': 'TMDB', 'anime': 'Kitsu', 'book': 'Open Library'}.get(kind, 'Fonte externa')
                logger.warning('admin_catalog_enrichment_failed provider=%s error_type=%s',
                               provider_name, type(exc).__name__)
                self.catalog_external_notice = (
                    f'{provider_name}: falha ao consultar a fonte externa. Os registros cadastrados continuam disponíveis.'
                )
        self.catalog_items = items
        self.catalog_total = result['total']
        self.catalog_page = result['page']
        self.catalog_next_page = result.get('next_page') or 0

    async def _load_catalog(self, media_type: str):
        if media_type not in ('movie', 'series', 'anime', 'book') or self.catalog_loading:
            return
        self.catalog_type = media_type
        self.catalog_error = ''
        self.catalog_notice = ''
        self.catalog_loading = True
        yield
        admin_authorized = False
        try:
            async with asyncio.timeout(ADMIN_CATALOG_LOAD_DEADLINE_SECONDS):
                allowed = await self._require_admin('catalog', load_identity=False)
                if allowed is not True:
                    if allowed is not False:
                        yield allowed
                    return
                admin_authorized = True
                await self._fetch_catalog()
        except TimeoutError:
            self.catalog_error = 'A listagem excedeu o tempo limite. Verifique a conexão e tente novamente.'
        except APIError as exc:
            self.catalog_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        except Exception as exc:
            logger.error('admin_catalog_load_failed error_type=%s', type(exc).__name__)
            self.catalog_error = 'Não foi possível carregar as obras. Tente novamente.'
        finally:
            self.catalog_loading = False
        # The profile/avatar is optional for the catalog. Fetch it only after
        # publishing the loaded items and clearing the catalog spinner.
        if admin_authorized and self._token() and not self.admin_identity_loaded:
            async for event in self._load_admin_identity(session_validated=True):
                if event is not None:
                    yield event

    @rx.event
    async def load_catalog_movies(self):
        async for event in self._open_catalog('movie'):
            yield event

    @rx.event
    async def load_catalog_series(self):
        async for event in self._open_catalog('series'):
            yield event

    @rx.event
    async def load_catalog_anime(self):
        async for event in self._open_catalog('anime'):
            yield event

    @rx.event
    async def load_catalog_books(self):
        async for event in self._open_catalog('book'):
            yield event

    async def _open_catalog(self, media_type: str):
        if self.catalog_loading:
            return
        self.catalog_query = ''
        self.catalog_page = 1
        self.catalog_items = []
        self.catalog_total = 0
        self.catalog_next_page = 0
        self.catalog_create_source = 'openlibrary' if media_type == 'book' else ('jikan' if media_type == 'anime' else 'tmdb')
        self.close_catalog_editor()
        async for event in self._load_catalog(media_type):
            yield event

    @rx.event
    def update_catalog_query(self, value: str):
        self.catalog_query = value[:120]

    @rx.event
    async def show_all_catalog(self):
        async for event in self._open_catalog(self.catalog_type):
            yield event

    @rx.event
    async def search_catalog(self, form: dict):
        if self.catalog_loading:
            return
        self.catalog_query = str(form.get('search', '')).strip()[:120]
        self.catalog_page = 1
        async for event in self._load_catalog(self.catalog_type):
            yield event

    @rx.event
    def set_catalog_create_source(self, value: str):
        self.catalog_create_source = value[:40].strip().lower()

    @rx.event
    async def change_catalog_page(self, page: int):
        if self.catalog_loading or page < 1 or page == self.catalog_page:
            return
        self.catalog_page = page
        async for event in self._load_catalog(self.catalog_type):
            yield event

    @rx.event
    def open_catalog_editor(self, item: dict):
        self.catalog_edit_id = str(item.get('id') or '')
        self.catalog_edit_title = str(item.get('title') or '')
        self.catalog_edit_description = str(item.get('description') or '')
        self.catalog_edit_cover = str(item.get('cover_url') or '')
        self.catalog_edit_manual = not bool(str(item.get('external_source') or '').strip())
        self.catalog_edit_cover_filename = ''
        self._discard_catalog_cover()
        self.catalog_edit_year = str(item.get('year') or '')
        self.catalog_error = ''

    @rx.event
    def close_catalog_editor(self):
        self.catalog_edit_id = ''
        self.catalog_edit_title = ''
        self.catalog_edit_description = ''
        self.catalog_edit_cover = ''
        self.catalog_edit_year = ''
        self.catalog_edit_manual = False
        self.catalog_edit_cover_filename = ''
        self._discard_catalog_cover()

    def _discard_catalog_cover(self):
        if self._catalog_cover_path:
            Path(self._catalog_cover_path).unlink(missing_ok=True)
        self._catalog_cover_path = ''
        self._catalog_cover_mime = ''
        self._catalog_cover_mode = ''
        self._catalog_cover_uploaded_url = ''
        self.catalog_create_cover_filename = ''
        self.catalog_edit_cover_filename = ''

    @rx.event
    async def stage_catalog_cover(self, files: list[rx.UploadFile], mode: str):
        # Sessão de admin antes de ler ou gravar qualquer arquivo (corrigir-achados-auditoria-seguranca).
        allowed = await self._require_admin('catalog', load_identity=False)
        if allowed is not True:
            return allowed if allowed is not False else None
        if mode not in ('create', 'edit'):
            self.catalog_error = 'A operação de capa é inválida.'
            return
        if mode == 'edit' and not self.catalog_edit_manual:
            self.catalog_error = 'Capas de obras externas continuam vindo do provedor.'
            return
        if len(files) != 1:
            self.catalog_error = 'Selecione uma imagem para a capa.'
            return
        content = await files[0].read(UPLOAD_READ_LIMIT)
        formats = ((b'\x89PNG\r\n\x1a\n', 'png', 'image/png'), (b'\xff\xd8\xff', 'jpg', 'image/jpeg'),
                   (b'GIF87a', 'gif', 'image/gif'), (b'GIF89a', 'gif', 'image/gif'), (b'RIFF', 'webp', 'image/webp'))
        match = next(((ext, mime) for signature, ext, mime in formats if content.startswith(signature)), None)
        if match and match[0] == 'webp' and content[8:12] != b'WEBP':
            match = None
        if not match or not 0 < len(content) <= 5 * 1024 * 1024:
            self.catalog_error = 'Envie uma imagem PNG, JPG, WEBP ou GIF válida de até 5 MB.'
            return
        self._discard_catalog_cover()
        extension, mime = match
        relative = f'catalog/staged-cover-{uuid.uuid4().hex}.{extension}'
        path = rx.get_upload_dir() / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        self._catalog_cover_path = str(path)
        self._catalog_cover_mime = mime
        self._catalog_cover_mode = mode
        if mode == 'create':
            self.catalog_create_cover_filename = path.name
        else:
            self.catalog_edit_cover_filename = path.name
        self.catalog_error = ''
        return rx.clear_selected_files('catalog_cover_create_upload' if mode == 'create' else 'catalog_cover_edit_upload')

    @rx.event
    def clear_staged_catalog_cover(self):
        self._discard_catalog_cover()
        self.catalog_edit_cover_filename = ''
        self.catalog_error = 'Seleção de capa removida.'

    async def _catalog_cover_cloudinary_url(self, *, mode: str, token: str) -> str:
        if not self._catalog_cover_path:
            return ''
        if self._catalog_cover_mode != mode:
            raise APIError('A seleção da capa pertence a outra operação. Selecione a imagem novamente.')
        if self._catalog_cover_uploaded_url:
            return self._catalog_cover_uploaded_url
        content = Path(self._catalog_cover_path).read_bytes()
        uploaded = await upload_manual_cover(admin_id=self.user_id, content=content, mime=self._catalog_cover_mime)
        if self._token() != token:
            raise APIError('A sessão mudou durante o envio. A capa anterior foi preservada.')
        self._catalog_cover_uploaded_url = uploaded.secure_url
        return uploaded.secure_url

    @rx.event
    def open_catalog_delete(self, item: dict):
        if not item.get('id'):
            self.catalog_error = 'Cadastre a obra antes de excluí-la.'
            return
        self.catalog_delete_id = str(item.get('id'))
        self.catalog_delete_title = str(item.get('title') or 'esta obra')[:500]
        self.catalog_error = ''
        self.catalog_notice = ''

    @rx.event
    def close_catalog_delete(self):
        if not self.catalog_delete_loading:
            self.catalog_delete_id = ''
            self.catalog_delete_title = ''

    @rx.event
    async def confirm_catalog_delete(self):
        if self.catalog_delete_loading or not self.catalog_delete_id:
            return
        token = self._token()
        record_id = self.catalog_delete_id
        title = self.catalog_delete_title
        self.catalog_delete_loading = True
        self.catalog_error = ''
        self.catalog_notice = ''
        yield
        try:
            allowed = await self._require_admin('catalog')
            if allowed is not True:
                if allowed is not False and (token == self._token() or not self._token()):
                    yield allowed
                return
            if token != self._token() or record_id != self.catalog_delete_id:
                return
            await request('DELETE', f'/admin/catalog/{record_id}', group='social', token=token)
            if token != self._token() or record_id != self.catalog_delete_id:
                return
            self.catalog_delete_id = ''
            self.catalog_delete_title = ''
            self.catalog_notice = f'“{title}” foi excluída.'
            await self._fetch_catalog()
        except APIError as exc:
            if token != self._token():
                return
            self.catalog_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.catalog_delete_loading = False

    @rx.event
    def set_catalog_edit_title(self, value: str):
        self.catalog_edit_title = value[:500]

    @rx.event
    def set_catalog_edit_description(self, value: str):
        self.catalog_edit_description = value[:20000]

    @rx.event
    def set_catalog_edit_cover(self, value: str):
        self.catalog_edit_cover = value[:1000]

    @rx.event
    def set_catalog_edit_year(self, value: str):
        self.catalog_edit_year = value[:4]

    @rx.event
    async def save_catalog_edit(self):
        if self.catalog_edit_loading or not self.catalog_edit_id:
            return
        token = self._token()
        fields = {name: getattr(self, name) for name in (
            'catalog_edit_id', 'catalog_edit_title', 'catalog_edit_description',
            'catalog_edit_cover', 'catalog_edit_year')}
        title = self.catalog_edit_title.strip()
        year = self.catalog_edit_year.strip()
        if not title:
            self.catalog_error = 'O título é obrigatório.'
            return
        if year and (not year.isdecimal() or int(year) < 1800 or int(year) > 2200):
            self.catalog_error = 'Informe um ano entre 1800 e 2200.'
            return
        self.catalog_edit_loading = True
        self.catalog_error = ''
        self.catalog_notice = ''
        yield
        try:
            allowed = await self._require_admin('catalog')
            if allowed is not True:
                if allowed is not False and (token == self._token() or not self._token()):
                    yield allowed
                return
            if not self._action_is_current(token, fields):
                return
            cover_url = fields['catalog_edit_cover'].strip() or None
            if self.catalog_edit_manual and self._catalog_cover_path:
                cover_url = await self._catalog_cover_cloudinary_url(mode='edit', token=token)
                if not self._action_is_current(token, fields):
                    return
            await request(
                'PUT', f'/admin/catalog/{fields["catalog_edit_id"]}', group='social', token=token,
                data={'title': title, 'description': fields['catalog_edit_description'].strip() or None,
                      'cover_url': cover_url,
                      'year': int(year) if year else None},
            )
            if not self._action_is_current(token, fields):
                return
            self.close_catalog_editor()
            fields = {name: getattr(self, name) for name in fields}
            self.catalog_notice = 'Obra atualizada.'
            await self._fetch_catalog()
        except APIError as exc:
            if not self._action_is_current(token, fields):
                return
            self.catalog_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.catalog_edit_loading = False

    @rx.event
    async def create_catalog_item(self, form: dict):
        if self.catalog_create_loading:
            return
        source = str(form.get('external_source', '')).strip().lower()
        external_id = str(form.get('external_id', '')).strip()
        title = str(form.get('title', '')).strip()
        year_value = str(form.get('year', '')).strip()
        manual = source == 'manual'
        if not title or (not manual and not external_id):
            self.catalog_error = 'Informe o identificador externo e o título.'
            return
        if year_value and (not year_value.isdecimal() or int(year_value) < 1800 or int(year_value) > 2200):
            self.catalog_error = 'Informe um ano entre 1800 e 2200.'
            return
        source_ok = manual or ((self.catalog_type in ('movie', 'series') and source == 'tmdb')
                     or (self.catalog_type == 'book' and source == 'openlibrary')
                     or (self.catalog_type == 'anime' and source in ('jikan', 'kitsu')))
        if not source_ok:
            self.catalog_error = 'A fonte externa não corresponde ao tipo desta seção.'
            return
        self.catalog_create_loading = True
        self.catalog_error = ''
        self.catalog_notice = ''
        yield
        try:
            allowed = await self._require_admin('catalog')
            if allowed is not True:
                if allowed is not False:
                    yield allowed
                return
            cover_url = str(form.get('cover_url', '')).strip() or None
            if manual and self._catalog_cover_path:
                cover_url = await self._catalog_cover_cloudinary_url(mode='create', token=self._token())
            payload = {'external_source': source, 'media_type': self.catalog_type, 'title': title,
                       'description': str(form.get('description', '')).strip() or None,
                       'cover_url': cover_url,
                       'year': int(year_value) if year_value else None}
            if not manual:
                payload['external_id'] = external_id
            result = await request(
                'POST', '/admin/catalog', group='social', token=self._token(),
                data=payload,
            )
            if not isinstance(result, dict) or not isinstance(result.get('item'), dict):
                raise APIError('O serviço não retornou a obra cadastrada.')
            item = result['item']
            if result.get('created') is True:
                self._discard_catalog_cover()
                self.catalog_query = title[:120]
                self.catalog_page = 1
                self.catalog_notice = 'Obra cadastrada no catálogo.'
                await self._fetch_catalog()
            else:
                self.open_catalog_editor(item)
                self.catalog_notice = 'Essa identidade já existe. Abrimos o registro atual para edição.'
        except APIError as exc:
            self.catalog_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.catalog_create_loading = False

    async def _fetch_reports(self):
        result = await request(
            'GET', '/admin/reports', group='social', token=self._token(),
            params={'status': self.reports_status_filter, 'target_type': self.reports_type_filter,
                    'reason': self.reports_reason_filter, 'page': self.reports_page, 'per_page': 25},
        )
        if not isinstance(result, dict) or not isinstance(result.get('items'), list):
            raise APIError('O serviço retornou reports em formato inesperado.')
        if any(not isinstance(item, dict) for item in result['items']):
            raise APIError('O serviço retornou reports em formato inesperado.')
        if not isinstance(result.get('total'), int) or not isinstance(result.get('page'), int):
            raise APIError('O serviço não retornou os dados de paginação dos reports.')
        self.reports = [
            {
                'id': str(item.get('id') or ''),
                'created_at': str(item.get('created_at') or ''),
                'reporter_user_id': str(item.get('reporter_user_id') or ''),
                'target_type': str(item.get('target_type') or ''),
                'target_id': str(item.get('target_id') or ''),
                'reason': str(item.get('reason') or ''),
                'description': str(item.get('description') or ''),
                'target_snapshot': json.dumps(item.get('target_snapshot'), ensure_ascii=False) if item.get('target_snapshot') else '',
                'status': str(item.get('status') or 'pending'),
                'reviewer_user_id': str(item.get('reviewer_user_id') or ''),
                'decision': str(item.get('decision') or ''),
                'reviewed_at': str(item.get('reviewed_at') or ''),
            }
            for item in result['items']
        ]
        self.reports_total = result['total']
        self.reports_page = result['page']
        self.reports_next_page = result.get('next_page') or 0

    async def _load_reports(self):
        if self.reports_loading:
            return
        self.reports_error = ''
        self.reports_notice = ''
        self.reports_loading = True
        yield
        try:
            allowed = await self._require_admin('reports')
            if allowed is not True:
                if allowed is not False:
                    yield allowed
                return
            await self._fetch_reports()
        except APIError as exc:
            self.reports_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.reports_loading = False

    @rx.event
    async def load_reports(self):
        self.reports_status_filter = 'pending'
        self.reports_type_filter = ''
        self.reports_reason_filter = ''
        self.reports_page = 1
        async for event in self._load_reports():
            if event is not None:
                yield event

    @rx.event
    async def search_reports(self, form: dict):
        if self.reports_loading:
            return
        self.reports_status_filter = str(form.get('status', '')).strip()
        self.reports_type_filter = str(form.get('target_type', '')).strip()
        self.reports_reason_filter = str(form.get('reason', '')).strip()
        self.reports_page = 1
        async for event in self._load_reports():
            yield event

    @rx.event
    async def change_reports_page(self, page: int):
        if self.reports_loading or page < 1 or page == self.reports_page:
            return
        self.reports_page = page
        async for event in self._load_reports():
            yield event

    @rx.event
    def open_report_review(self, report_id: str, status: str):
        if status not in ('reviewing', 'resolved', 'rejected'):
            return
        self.report_review_id = report_id
        self.report_review_status = status
        self.report_review_decision = ''
        self.reports_error = ''

    @rx.event
    def close_report_review(self):
        self.report_review_id = ''
        self.report_review_status = ''
        self.report_review_decision = ''

    @rx.event
    def set_report_review_decision(self, value: str):
        self.report_review_decision = value[:2000]

    @rx.event
    def open_report_target_removal(self, report_id: str):
        report = next((row for row in self.reports if row.get('id') == report_id), None)
        if (not report or report.get('target_type') not in ('post', 'media', 'comment', 'review')
                or report.get('status') not in ('pending', 'reviewing')):
            return
        self.report_removal_id = report_id
        self.report_removal_type = report['target_type']
        self.report_removal_target_id = report.get('target_id', '')
        self.report_removal_decision = ''
        self.reports_error = ''

    @rx.event
    def close_report_target_removal(self):
        if self.report_removal_loading:
            return
        self.report_removal_id = ''
        self.report_removal_type = ''
        self.report_removal_target_id = ''
        self.report_removal_decision = ''

    @rx.event
    def set_report_removal_decision(self, value: str):
        self.report_removal_decision = value[:2000]

    @rx.event
    async def confirm_report_target_removal(self):
        if self.report_removal_loading or not self.report_removal_id:
            return
        decision = self.report_removal_decision.strip()
        if not decision:
            self.reports_error = 'A removal decision and reason are required.'
            return
        token = self._token()
        fields = {
            'report_removal_id': self.report_removal_id,
            'report_removal_type': self.report_removal_type,
            'report_removal_decision': self.report_removal_decision,
        }
        self.report_removal_loading = True
        self.reports_error = ''
        self.reports_notice = ''
        yield
        try:
            allowed = await self._require_admin('reports')
            if allowed is not True:
                if allowed is not False:
                    yield allowed
                return
            if not self._action_is_current(token, fields):
                return
            result = await request(
                'POST', f'/admin/reports/{fields["report_removal_id"]}/remove-target',
                group='social', token=token,
                data={'decision': decision},
            )
            if not self._action_is_current(token, fields):
                return
            if not isinstance(result, dict) or result.get('success') is not True:
                raise APIError('The moderation service did not confirm target removal.')
            removal_notice = {
                'post': 'Publicacao removida; report e snapshot preservados.',
                'media': 'Obra ocultada; referencias historicas preservadas.',
                'comment': 'Comentario removido; publicacao e report preservados.',
                'review': 'Avaliacao removida; status na biblioteca preservado.',
            }[fields['report_removal_type']]
            self.report_removal_id = ''
            self.report_removal_type = ''
            self.report_removal_target_id = ''
            self.report_removal_decision = ''
            async for event in self._load_reports():
                if event is not None:
                    yield event
            self.reports_notice = removal_notice
        except APIError as exc:
            if not self._action_is_current(token, fields):
                return
            self.reports_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.report_removal_loading = False

    @rx.event
    async def save_report_review(self):
        if self.report_review_loading or not self.report_review_id:
            return
        token = self._token()
        fields = {name: getattr(self, name) for name in (
            'report_review_id', 'report_review_status', 'report_review_decision')}
        decision = self.report_review_decision.strip()
        if not decision:
            self.reports_error = 'Registre uma decisão antes de atualizar o report.'
            return
        self.report_review_loading = True
        self.reports_error = ''
        self.reports_notice = ''
        yield
        try:
            allowed = await self._require_admin('reports')
            if allowed is not True:
                if allowed is not False and (token == self._token() or not self._token()):
                    yield allowed
                return
            if not self._action_is_current(token, fields):
                return
            await request(
                'PUT', f'/admin/reports/{fields["report_review_id"]}', group='social', token=token,
                data={'status': fields['report_review_status'], 'decision': decision},
            )
            if not self._action_is_current(token, fields):
                return
            self.close_report_review()
            fields = {name: getattr(self, name) for name in fields}
            self.reports_notice = 'Revisão registrada na auditoria.'
            await self._fetch_reports()
        except APIError as exc:
            if not self._action_is_current(token, fields):
                return
            self.reports_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.report_review_loading = False

    @rx.event
    async def load_dashboard(self):
        if self.dashboard_loading:
            return
        self.dashboard_loading = True
        self.dashboard_error = ''
        yield
        try:
            if not self._token():
                yield rx.redirect('/admin/login')
                return
            if not await self._validate_session():
                if not self._token():
                    yield rx.redirect('/admin/login')
                else:
                    self.dashboard_error = self.error_message or 'Não foi possível verificar sua sessão. Tente novamente.'
                return
            if not self.is_admin:
                yield rx.redirect('/')
                return
            async for event in self._load_admin_identity(session_validated=True):
                if event is not None:
                    yield event
                    return
            result = await request('GET', '/admin/dashboard', group='social', token=self._token())
            if not isinstance(result, dict):
                raise APIError('O serviço retornou dados inesperados para o dashboard.')
            keys = ('users_total', 'posts_total', 'media_total', 'reports_pending')
            if any(not isinstance(result.get(key), (int, float)) for key in keys):
                raise APIError('O serviço não retornou todos os indicadores do dashboard.')
            self.dashboard_stats = {key: str(result[key]) for key in keys}
            recent = result.get('recent_posts', [])
            if not isinstance(recent, list) or any(not isinstance(item, dict) for item in recent):
                raise APIError('O serviço retornou atividade recente em formato inesperado.')
            self.recent_posts = [
                {
                    'id': str(item.get('id') or ''),
                    'user_id': str(item.get('user_id') or ''),
                    'created_at': str(item.get('created_at') or ''),
                }
                for item in recent
            ]
            pending = result.get('pending_reports', [])
            if not isinstance(pending, list) or any(not isinstance(item, dict) for item in pending):
                raise APIError('O serviço retornou reports pendentes em formato inesperado.')
            self.pending_reports = [
                {
                    'id': str(item.get('id') or ''),
                    'target_type': str(item.get('target_type') or ''),
                    'reason': str(item.get('reason') or ''),
                    'created_at': str(item.get('created_at') or ''),
                }
                for item in pending
            ]
            self.dashboard_updated_at = datetime.now().astimezone().strftime('%d/%m/%Y %H:%M')
        except APIError as exc:
            self.dashboard_error = str(exc)
            if exc.status == 401:
                self._clear_session()
                yield rx.redirect('/admin/login')
            elif exc.status == 403:
                yield rx.redirect('/')
        finally:
            self.dashboard_loading = False
