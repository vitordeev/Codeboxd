"""Social UI state backed by Xano endpoints."""
import asyncio
import json
import os
import re
import uuid
import time
import math
import hashlib
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import TypedDict
import reflex as rx
from reflex.constants import Endpoint
from .session import SessionState
from .messages import MessagesState
from ..services import catalog
from ..services.api import APIError, base_url, request, rows
from ..services.uploads import upload_file
from ..services.post_image_flow import prepare_image
from ..services.cloudinary_uploads import UPLOAD_READ_LIMIT, upload_profile_banner_image, upload_profile_image


class PublicListGroup(TypedDict):
    user_id: str
    display_name: str
    avatar_url: str
    lists: list[dict[str, str]]

# Per-session navigation cache (keys include the token; cleared on any write).
NAVIGATION_READ_TTL = 15
NAVIGATION_REFERENCE_TTL = 60
# Last copy kept only to answer a rate-limited (429) read of the same session.
NAVIGATION_STALE_TTL = 300

DEFAULT_MEDIA_LISTS = (
    ('Quero ver / ler', 'Obras para descobrir depois.'),
    ('Já assisti / li', 'Obras que você já terminou.'),
)
BROKEN_DEFAULT_LISTS = {
    'jã¡ assisti / li': ('Já assisti / li', 'Obras que você já terminou.'),
}

# Tasks stay outside Reflex state: they cannot be pickled. Keys contain only
# a session-local nonce, cache generation and a digest of the request.
_NAVIGATION_IN_FLIGHT: dict[tuple, asyncio.Task] = {}


async def shared_navigation_read(key, read):
    task = _NAVIGATION_IN_FLIGHT.get(key)
    if task is None:
        task = asyncio.create_task(read())
        _NAVIGATION_IN_FLIGHT[key] = task

        def finished(done):
            if _NAVIGATION_IN_FLIGHT.get(key) is done:
                del _NAVIGATION_IN_FLIGHT[key]
            # A cancelled waiter must not leave an unobserved task exception.
            if not done.cancelled(): done.exception()

        task.add_done_callback(finished)
    # Cancelling one consumer must not cancel another consumer's request.
    return deepcopy(await asyncio.shield(task))


def normalize_rating(value) -> str:
    """Accept either decimal separator, keeping the existing half-star scale."""
    try:
        rating = Decimal(str(value if value is not None else 0).strip().replace(',', '.'))
    except InvalidOperation as exc:
        raise ValueError('Invalid rating') from exc
    if not rating.is_finite() or not 0 <= rating <= 5 or (rating * 2) % 1:
        raise ValueError('Invalid rating')
    return '0' if rating == 0 else format(rating.normalize(), 'f')


def present_media(m: dict) -> dict[str,str]:
    details=m.get('details') or {}
    return {k:str(v or '') for k,v in dict(id=m.get('id',0),key=m.get('identity_key',''),
        title=m.get('title','Sem título'),kind=catalog.TYPES.get(m.get('media_type'),'Mídia'),
        year=m.get('year',''),cover=catalog.safe_url(m.get('cover_url')),description=m.get('description',''),
        backdrop=catalog.safe_url(m.get('backdrop_url')),
        source=m.get('external_source',''),external_id=m.get('external_id',''),
        details=' · '.join(f'{k}: {v}' for k,v in details.items()
            if k not in {'Kitsu ID', 'MyAnimeList ID', 'YouTube ID'}) if isinstance(details,dict) else '').items()}


# This buffer is local to a background task, never stored in Reflex state.
# Reusing the catalog loader preserves provider limits, ordering and fallbacks.
_HOME_CATALOG_FIELDS = (
    'featured_items', 'popular_movies', 'popular_series', 'home_collections',
    'home_collection_errors', 'home_collection_pages', 'home_collection_exhausted',
    'home_loaded', 'popular_exhausted',
    '_popular_pages', '_popular_loaded',
)


class _HomeCatalogBuffer:
    def __init__(self, state, stamp):
        for name in _HOME_CATALOG_FIELDS:
            setattr(self, name, deepcopy(getattr(state, name)))
        self._media = deepcopy(state._media)
        self._stamp = stamp
        self.notice = ''
        self.catalog_items = deepcopy(state.catalog_items)
        self._credential = state._token()
        self._navigation_scope = state._navigation_scope
        self._navigation_generation = state._navigation_generation
        self.navigation_generation = state._navigation_generation
        self._navigation_reads = deepcopy(state._navigation_reads)
        self.cache_before = deepcopy(self._navigation_reads)
        self.media_done = False
        self.media_error = None

    def _token(self):
        return self._credential

    def _forget_navigation_validation(self):
        # Live authorization failures are applied only under the owning lock.
        pass

    def _invalidate_navigation_reads(self):
        SocialState._invalidate_navigation_reads(self)

    async def _call(self, *args, **kwargs):
        return await SocialState._call(self, *args, **kwargs)

    async def _request_pages(self, *args, **kwargs):
        return await SocialState._request_pages(self, *args, **kwargs)

    def _failure(self, exc):
        self.notice = str(exc)

    def _route_stamp(self):
        return self._stamp

    async def _validate_navigation_session(self):
        # Authentication already ran foreground; this buffer cannot authorize actions.
        return None

    async def _load_media(self, **kwargs):
        try:
            await SocialState._load_media(self, **kwargs)
        except APIError as exc:
            self.media_error = exc
            raise
        finally:
            self.media_done = True

    async def _load_home_collections(self):
        await SocialState._load_home_collections(self)


class SocialState(SessionState):
    notice: str = ''
    busy: bool = False
    home_loading: bool = False
    home_notice: str = ''
    _home_request_id: int = 0
    _home_running_id: int = 0
    _home_media_pending: bool = False
    media_details_loading: bool = False
    media_interaction_loading: bool = False
    media_details_error: str = ''
    _media_generation: int = 0
    _profile_generation: int = 0
    _visit_generation: int = 0
    _interaction_generation: int = 0
    search_term: str = ''
    search_type: str = 'all'
    submitted_query: str = ''
    search_active: bool = False
    has_more_results: bool = True
    failed_covers: list[str] = []
    failed_avatar_urls: list[str] = []
    search_page: int = 1
    search_results: list[dict[str,str]] = []
    featured_items: list[dict[str,str]] = []
    popular_movies: list[dict[str,str]] = []
    popular_series: list[dict[str,str]] = []
    home_collections: dict[str,list[dict[str,str]]] = {key: [] for key in catalog.HOME_COLLECTIONS}
    home_collection_errors: list[str] = []
    home_collection_pages: dict[str,int] = {key: 1 for key in catalog.HOME_COLLECTIONS}
    home_collection_exhausted: list[str] = []
    home_collection_loading: list[str] = []
    home_loaded: bool = False
    popular_exhausted: list[str] = []
    popular_loading: list[str] = []
    _popular_pages: dict[str,int] = {'movie':1, 'series':1}
    _popular_loaded: list[str] = []
    catalog_items: list[dict[str,str]] = []
    selected: dict[str,str] = {'id':'','title':'','kind':'','year':'','cover':'','description':'','details':'','source':'','external_id':'','backdrop':''}
    recommendations: list[dict[str,str]] = []
    availability: list[dict[str,str]] = []
    community_reviews: list[dict[str,str]] = []
    selected_status: str = 'planned'
    selected_list_status: str = ''
    list_status_loading: bool = False
    list_status_saving: bool = False
    list_status_error: str = ''
    _list_status_generation: int = 0
    selected_rating: str = '0'
    guest_ratings: str = rx.LocalStorage('{}', name='codeboxd_guest_ratings', sync=True)
    trailers: list[dict[str,str]] = []
    selected_review: str = ''
    selected_spoiler: bool = False
    interaction_saving: bool = False
    interaction_saved: bool = False
    review_editor_open: bool = True
    _saved_interaction: dict = {}
    library: list[dict[str,str]] = []
    library_paginated: bool = False
    library_loading: bool = False
    library_has_more: bool = False
    library_error: str = ''
    _library_cursor: int = 0
    _library_generation: int = 0
    _library_owner: str = ''
    _library_retry_at: float = 0.0
    people: list[dict[str,str]] = []
    profile: dict[str,str] = {'user_id':'','username':'','display_name':'','bio':'','avatar_url':'','banner_url':''}
    profile_avatar_filename: str = ''
    profile_avatar_mime: str = ''
    _profile_avatar_path: str = ''
    _profile_avatar_uploaded_url: str = ''
    profile_avatar_remove_requested: bool = False
    # Banner preparado só em memória do backend: nunca é gravado no diretório de uploads.
    profile_banner_filename: str = ''
    profile_banner_mime: str = ''
    _profile_banner_content: bytes = b''
    _profile_banner_uploaded_url: str = ''
    profile_banner_remove_requested: bool = False
    profile_editor_open: bool = False
    # carregamento-fotos-perfil: círculo de carregamento no lugar de avisos sobre o envio.
    profile_avatar_staging: bool = False
    profile_banner_staging: bool = False
    profile_saving: bool = False
    profile_avatar_preview: str = ''
    profile_stats: str = ''
    profile_activity_loading: bool = False
    profile_people_loading: bool = False
    profile_activity_error: str = ''
    profile_people_error: str = ''
    profile_counts: dict[str,int] = {'followers':0,'following':0,'activities':0}
    profile_activity: list[dict[str,str]] = []
    followers: list[dict[str,str]] = []
    following: list[dict[str,str]] = []
    following_ids: list[str] = []
    following_pending: list[str] = []
    _follow_generation: int = 0
    # Bloqueio de membros e menu da foto de perfil (bloquear-membros-menu-perfil, 18/12/2026).
    blocked_ids: list[str] = []
    block_pending: list[str] = []
    block_confirm_user: str = ''
    block_confirm_name: str = ''
    block_confirm_action: str = ''
    block_error: str = ''
    profile_menu_key: str = ''
    _block_generation: int = 0
    posts: list[dict[str,str]] = []
    feed_error: str = ''
    feed_warning: str = ''
    feed_loading: bool = False
    _feed_generation: int = 0
    comments: list[dict[str,str]] = []
    selected_post: str = ''
    liked_posts: list[str] = []
    liking_posts: list[str] = []
    post_interaction_errors: dict[str,str] = {}
    discussion_loading: bool = False
    discussion_error: str = ''
    comment_saving: bool = False
    deleting_comments: list[str] = []
    comment_editor_token: str = ''
    _discussion_generation: int = 0
    edit_post_id: str = ''
    post_editor_token: str = ''
    edit_post_body: str = ''
    edit_post_media: str = '0'
    edit_post_spoiler: bool = False
    post_media_query: str = ''
    post_media_searching: bool = False
    post_media_results: list[dict[str,str]] = []
    post_media_selected: dict[str,str] = {'id':'','key':'','title':'','cover':''}
    post_image_filename: str = ''
    post_image_mime: str = ''
    post_existing_image_url: str = ''
    post_existing_image_provider: str = ''
    post_existing_image_revision: int = 0
    post_image_remove_requested: bool = False
    edit_comment_id: str = ''
    edit_comment_body: str = ''
    lists: list[dict[str,str]] = []
    list_scope: str = 'own'
    public_list_authors: dict[str,dict[str,str]] = {}
    quick_lists: list[dict[str,str]] = []
    list_items: list[dict[str,str]] = []
    selected_list: dict[str,str] = {'id':'','title':'','description':'','user_id':'','is_public':'True'}
    list_media_query: str = ''
    list_media_results: list[dict[str,str]] = []
    list_media_searching: bool = False
    list_media_error: str = ''
    list_item_saving: bool = False
    list_saving: bool = False
    media_list_open: bool = False
    media_list_loading: bool = False
    media_list_options: list[dict[str,str]] = []
    media_list_target: str = ''
    media_list_error: str = ''
    _list_search_generation: int = 0
    _list_media_candidates: dict[str,dict] = {}
    _media: dict[str,dict] = {}
    _results: dict[str,dict] = {}
    _local_search_page: int = 0
    _local_search_has_more: bool = False
    _selected_raw: dict = {}
    _profiles: dict[str,dict] = {}
    _post_media_candidates: dict[str,dict] = {}
    _post_media_raw: dict = {}
    _post_image_path: str = ''
    _identity: int = 0
    _navigation_reads: dict = {}
    _navigation_generation: int = 0
    _navigation_scope: str = ''
    visible_count: int = 20
    post_editor_open: bool = False
    post_saving: bool = False
    post_image_staging: bool = False
    list_editor_open: bool = False
    report_dialog_open: bool = False
    report_target_type: str = ''
    report_target_id: str = ''
    report_reason: str = 'spam'
    report_description: str = ''
    report_sending: bool = False
    report_error: str = ''
    _report_retry_at: float = 0.0

    @rx.event
    def set_post_editor_open(self, value: bool):
        if self.post_saving or self.post_image_staging: return
        if not value:
            self.cancel_post()
        elif self.is_authenticated:
            self.post_editor_open = True
        else:
            return rx.redirect('/login')

    @rx.event
    def set_list_editor_open(self, value: bool):
        self.list_editor_open = value

    @rx.event
    def update_search_term(self, value: str):
        self.search_term=value[:200]

    @rx.event
    def set_selected_status(self, value: str):
        if value in ('planned','in_progress','completed','dropped'):
            self.selected_status=value

    @rx.event
    def set_selected_rating(self, value: str):
        try:
            value = normalize_rating(value)
        except ValueError:
            return
        self.selected_rating=value
        if not self.is_authenticated and self.selected.get('key'):
            try: ratings=json.loads(self.guest_ratings or '{}')
            except (TypeError,ValueError): ratings={}
            if not isinstance(ratings,dict): ratings={}
            ratings[self.selected['key']]=value
            self.guest_ratings=json.dumps(ratings,separators=(',',':'))
            self.notice='Nota salva somente neste navegador. Entre para publicar uma crítica e organizar suas obras.'

    @rx.var
    def selected_rating_value(self) -> float:
        try:
            return float(normalize_rating(self.selected_rating))
        except ValueError:
            return 0.0

    def _restore_guest_rating(self):
        if self.is_authenticated or not self.selected.get('key'): return
        try: ratings=json.loads(self.guest_ratings or '{}')
        except (TypeError,ValueError): return
        value=ratings.get(self.selected['key']) if isinstance(ratings,dict) else None
        if value is not None:
            try: self.selected_rating=normalize_rating(value)
            except ValueError: pass

    async def _load_trailers(self):
        stamp=self._media_stamp(); item=deepcopy(self._selected_raw)
        self.trailers=[]
        try:
            result=await catalog.trailers(item)
            if stamp==self._media_stamp(): self.trailers=result
        except APIError as exc:
            if stamp==self._media_stamp(): self.media_details_error=str(exc)

    async def _load_availability(self):
        stamp=self._media_stamp(); item=deepcopy(self._selected_raw)
        self.availability=[]
        try:
            result=await catalog.availability(item)
            if stamp==self._media_stamp(): self.availability=result
        except APIError as exc:
            if stamp==self._media_stamp(): self.media_details_error=str(exc)

    def _route_stamp(self):
        return (self._visit_generation,self.router.url.path,
                tuple(sorted(self.router.url.query_parameters.items())),self._token())

    def _media_stamp(self):
        return (self._media_generation,self._route_stamp(),
                self._selected_raw.get('identity_key') or self._selected_raw.get('id'))

    def _search_stamp(self):
        return (self._route_stamp(),self.submitted_query,self.search_type,self.search_active)

    @rx.event
    def new_post(self):
        if self.post_saving or self.post_image_staging: return
        if not self.is_authenticated: return rx.redirect('/login')
        self.cancel_post()
        self.post_editor_token=uuid.uuid4().hex
        self.post_editor_open = True

    @rx.event
    def update_post_media_query(self, value: str):
        self.post_media_query=value[:160]

    @rx.event
    async def search_post_media(self):
        query=self.post_media_query.strip()
        self.post_media_results=[]
        self._post_media_candidates={}
        if not query:
            self.notice='Digite o nome de uma obra para pesquisar.'
            return
        self.post_media_searching=True
        yield
        try:
            found,errors=await catalog.search(query,'all')
            candidates={str(item.get('identity_key') or ''):item for item in found
                        if item.get('identity_key')}
            for item in self._media.values():
                if catalog.title_score(query,item)>0:
                    candidates[str(item.get('identity_key') or '')]=item
            candidates.pop('',None)
            self._post_media_candidates=candidates
            ranked=catalog.relevant_results(query,list(candidates.values()))
            self.post_media_results=[present_media(item) for item in ranked[:12]]
            self.notice=' '.join(errors) or ('Nenhuma obra encontrada.' if not self.post_media_results else '')
        except APIError as exc:
            self.notice=str(exc)
        finally:
            self.post_media_searching=False

    @rx.event
    def select_post_media(self, key: str):
        item=self._post_media_candidates.get(key)
        if not item: return
        self._post_media_raw=item
        selected=present_media(item)
        self.post_media_selected={k:selected[k] for k in ('id','key','title','cover')}
        self.edit_post_media=str(item.get('id') or '0')
        self.post_media_results=[]

    @rx.event
    def clear_post_media(self):
        self._post_media_raw={}
        self.post_media_selected={'id':'','key':'','title':'','cover':''}
        self.edit_post_media='0'

    async def _persist_post_media(self) -> int:
        if not self._post_media_raw:
            return 0
        try:
            media_id=int(self._post_media_raw.get('id') or 0)
        except (TypeError,ValueError):
            media_id=0
        if media_id:
            return media_id
        payload={key:self._post_media_raw[key] for key in
                 ('external_source','external_id','media_type','title','description','cover_url','year','details')}
        result=await self._call('POST','/media',payload)
        self._post_media_raw=result
        selected=present_media(result)
        self.post_media_selected={k:selected[k] for k in ('id','key','title','cover')}
        return int(result['id'])

    @rx.event
    async def stage_post_image(self, files: list[rx.UploadFile]):
        if self.post_image_staging: return
        self.post_image_staging=True
        yield
        result=None
        try:
            result=await self._stage_post_image(files)
        finally:
            self.post_image_staging=False
        if result is not None:
            yield result

    async def _stage_post_image(self, files: list[rx.UploadFile]):
        if self.post_saving: return
        if not await self._require_user(): return rx.redirect('/login')
        if len(files)!=1:
            self.notice='Selecione uma imagem.'
            return
        context=(self.user_id,self._token(),self.post_editor_token)
        content=await files[0].read(UPLOAD_READ_LIMIT)
        if context!=(self.user_id,self._token(),self.post_editor_token): return
        if len(content)>5*1024*1024:
            self.notice='A imagem deve ter no m\u00e1ximo 5 MB.'
            return
        signatures=((b'\x89PNG\r\n\x1a\n','png','image/png'),
            (b'\xff\xd8\xff','jpg','image/jpeg'),(b'GIF87a','gif','image/gif'),
            (b'GIF89a','gif','image/gif'),(b'RIFF','webp','image/webp'))
        match=next(((ext,mime) for signature,ext,mime in signatures if content.startswith(signature)),None)
        if match and match[0]=='webp' and content[8:12]!=b'WEBP': match=None
        if not match:
            self.notice='Envie uma imagem PNG, JPG, WEBP ou GIF v\u00e1lida.'
            return
        self._discard_post_upload()
        extension,mime=match
        relative=f'posts/staged-{uuid.uuid4().hex}.{extension}'
        path=rx.get_upload_dir()/relative
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(content)
        self._post_image_path=str(path)
        self.post_image_filename=relative
        self.post_image_mime=mime
        self.post_image_remove_requested=False
        self.notice='Imagem carregada. Ela ser\u00e1 salva junto com a publica\u00e7\u00e3o.'
        return rx.clear_selected_files('post_image_upload')

    def _discard_post_upload(self):
        if self._post_image_path:
            Path(self._post_image_path).unlink(missing_ok=True)
        self._post_image_path=''
        self.post_image_filename=''
        self.post_image_mime=''

    @rx.event
    def remove_post_image(self):
        if self.post_image_staging or self.post_saving: return
        self._discard_post_upload()
        self.notice='Imagem removida do rascunho.'

    @rx.event
    def remove_existing_post_image(self):
        if self.post_saving or self.post_image_staging: return
        if self.post_existing_image_provider!='cloudinary': return
        self._discard_post_upload()
        self.post_image_remove_requested=not self.post_image_remove_requested

    @rx.var
    def suggested_people(self) -> list[dict[str,str]]:
        return [p for p in self.people if p['user_id'] != str(self.user_id)][:5]

    @rx.var
    def visible_library(self) -> list[dict[str,str]]:
        return self.library if self.library_paginated else self.library[:self.visible_count]

    @rx.var
    def visible_people(self) -> list[dict[str,str]]:
        return self.people[:self.visible_count]

    @rx.var
    def visible_posts(self) -> list[dict[str,str]]:
        return self.posts[:self.visible_count]

    @rx.var
    def visible_lists(self) -> list[dict[str,str]]:
        return self.lists[:self.visible_count]

    @rx.var
    def public_list_groups(self) -> list[PublicListGroup]:
        if self.user_id and self.list_scope=='own': return []
        groups: dict[str,PublicListGroup] = {}
        for item in self.visible_lists:
            uid=item.get('user_id','')
            if uid not in groups:
                author=self.public_list_authors.get(uid,{})
                groups[uid]=dict(user_id=uid,display_name=author.get('display_name') or 'Usuário',
                    avatar_url=author.get('avatar_url',''),lists=[])
            groups[uid]['lists'].append(item)
        return list(groups.values())

    @rx.event
    def show_more(self):
        self.visible_count+=20

    @rx.event
    async def visit(self, section: str):
        self._visit_generation+=1
        generation=self._visit_generation
        self.visible_count=20; self.busy=True; self.notice=''
        yield
        try:
            if section == 'home':
                event = await self._prepare_home_background()
                if event is not None:
                    yield event
                return
            if section == 'profile':
                async for event in self._profile_updates():
                    yield event
                return
            if section in ('media','external'):
                async for event in self._media_updates(section=='external'):
                    yield event
                return
            loaders={'home':self.load_home,'library':self.load_library,'community':self.load_community,
                     'profile':self.load_profile,'feed':self.load_feed,'lists':self.load_lists,
                     'media':self.load_media,'external':self.load_external_media}
            if section in loaders:
                result=await loaders[section]()
                if result: yield result
        finally:
            if generation==self._visit_generation: self.busy=False

    def _reset_personal(self):
        self._list_status_generation+=1; self._follow_generation+=1; self._feed_generation+=1
        self.selected_list_status=''; self.list_status_error=''; self.list_status_loading=False
        self.following_pending=[]; self.feed_error=''; self.feed_warning=''; self.feed_loading=False
        self._block_generation+=1; self.blocked_ids=[]; self.block_pending=[]; self.profile_menu_key=''
        self._close_block_confirm()
        self._library_generation+=1
        self._library_cursor=0; self._library_owner=''; self._library_retry_at=0.0
        self.library_loading=False; self.library_has_more=False; self.library_error=''
        self._navigation_reads={}
        self._navigation_generation+=1
        self.profile_activity_loading=False; self.profile_people_loading=False
        self.profile_activity_error=''; self.profile_people_error=''
        self.profile_counts={'followers':0,'following':0,'activities':0}
        self._saved_interaction = {}
        self.interaction_saved = False
        self.review_editor_open = True
        self._discard_post_upload()
        self.post_editor_open=False; self.list_editor_open=False
        self.report_dialog_open=False; self.report_target_type=''; self.report_target_id=''
        self.report_reason='spam'; self.report_description=''; self.report_sending=False
        self.report_error=''; self._report_retry_at=0.0
        self.library=[]; self.posts=[]; self.comments=[]; self.lists=[]; self.quick_lists=[]; self.list_items=[]
        self.list_scope='own'
        self.public_list_authors={}
        self.following_ids=[]; self.liked_posts=[]; self.selected_post=''
        self.edit_post_id=''; self.edit_post_body=''; self.edit_post_media='0'; self.edit_post_spoiler=False
        self.post_editor_token=''
        self.post_media_query=''; self.post_media_results=[]; self._post_media_candidates={}; self._post_media_raw={}
        self.post_media_selected={'id':'','key':'','title':'','cover':''}
        self.post_existing_image_url=''
        self.post_existing_image_provider=''; self.post_existing_image_revision=0
        self.post_image_remove_requested=False
        self.edit_comment_id=''; self.edit_comment_body=''
        self.selected_review=''; self.selected_rating='0'; self.selected_status='planned'; self.selected_spoiler=False
        self.trailers=[]
        self.selected_list={'id':'','title':'','description':'','user_id':'','is_public':'True'}
        self._reset_list_search()
        self.media_list_open=False; self.media_list_options=[]; self.media_list_target=''; self.media_list_error=''
        self.profile={'user_id':'','username':'','display_name':'','bio':'','avatar_url':'','banner_url':''}
        self.profile_activity=[]; self.profile_stats=''; self.followers=[]; self.following=[]

    async def _validate_session(self) -> bool:
        valid = await super()._validate_session()
        # A transient provider error leaves the cached identity intact. Preserve
        # its draft; an identity change or rejected session must still clear it.
        if self._identity != self.user_id or (not valid and not self.is_authenticated):
            self._reset_personal()
        self._identity = self.user_id
        return valid

    async def _validate_navigation_session(self) -> bool:
        valid=await super()._validate_navigation_session()
        if self._identity!=self.user_id or (not valid and not self.is_authenticated):
            self._reset_personal()
        self._identity=self.user_id
        return valid

    @rx.event
    def logout_social(self):
        self._reset_personal()
        self._identity=0
        return self.logout()

    @rx.var
    def owns_profile(self) -> bool:
        return self.user_id > 0 and self.profile.get('user_id') == str(self.user_id)

    @rx.var
    def owns_list(self) -> bool:
        return self.user_id > 0 and self.selected_list.get('user_id') == str(self.user_id)

    def _failure(self, exc: APIError):
        self.notice=str(exc)
        if exc.status==401:
            self._clear_session(); self._reset_personal(); self._identity=0

    def _invalidate_navigation_reads(self):
        self._navigation_reads={}; self._navigation_generation+=1

    async def _call(self, method, path, data=None, params=None, *, paginate=True):
        cacheable=method=='GET' and (path in ('/media','/profiles','/lists','/interactions','/feed','/posts','/likes','/blocks')
                                   or re.fullmatch(r'/profiles/[0-9]+',path) is not None)
        if path=='/media' and isinstance(params,dict) and params.get('search'):
            cacheable=False
        # Catalog and member directory are reference data: one minute is enough freshness.
        ttl=NAVIGATION_REFERENCE_TTL if path in ('/media','/profiles') else NAVIGATION_READ_TTL
        key=hashlib.sha256(json.dumps([self._token(),path,params,data,paginate],sort_keys=True).encode()).hexdigest()
        if method!='GET':
            self._invalidate_navigation_reads()
        generation=self._navigation_generation
        token=self._token()
        cached=self._navigation_reads.get(key) if cacheable else None
        if cached and cached[0]>time.monotonic():
            return deepcopy(cached[1])
        try:
            if cacheable:
                if not self._navigation_scope: self._navigation_scope=uuid.uuid4().hex
                inflight_key=(self._navigation_scope,generation,key)
                result=await shared_navigation_read(inflight_key,
                    lambda: self._request_pages(method,path,data,params,paginate=paginate,expected_token=token))
            else:
                result=await self._request_pages(method,path,data,params,paginate=paginate)
        except APIError as exc:
            if token!=self._token():
                raise APIError('Sessão alterada. Atualize a página.',409) from exc
            # Rate limited: keep showing this session's last copy instead of an error.
            if (exc.status==429 and cached and len(cached)>2 and cached[2]>time.monotonic()
                    and generation==self._navigation_generation):
                return deepcopy(cached[1])
            if exc.status in (401,403):
                self._invalidate_navigation_reads()
                self._forget_navigation_validation()
            raise
        finally:
            # Also discard reads started while a write was in flight.
            if method!='GET':
                self._invalidate_navigation_reads()
        if cacheable and generation==self._navigation_generation and token==self._token():
            now=time.monotonic()
            self._navigation_reads={k:v for k,v in self._navigation_reads.items()
                                    if (v[2] if len(v)>2 else v[0])>now}
            self._navigation_reads.pop(key,None)
            if len(self._navigation_reads)>=32:
                self._navigation_reads.pop(next(iter(self._navigation_reads)))
            self._navigation_reads[key]=(now+ttl,deepcopy(result),now+NAVIGATION_STALE_TTL)
        return result

    async def _request_pages(self, method, path, data=None, params=None, *, paginate=True, expected_token=None):
        token=self._token() if expected_token is None else expected_token
        if self._token()!=token: raise APIError('Sessão alterada. Atualize a página.',409)
        result=await request(method,path,token=token,data=data,params=params)
        if self._token()!=token: raise APIError('Sessão alterada. Atualize a página.',409)
        if method!='GET' or not paginate: return result
        # Read bounded API pages without truncating references or profile statistics.
        keys=[key for key,value in result.items() if isinstance(value,list)] if isinstance(result,dict) else []
        page=1
        while (isinstance(result,list) and len(result)==page*100) or any(len(result[key])==page*100 for key in keys):
            page+=1
            if page>100: raise APIError('Há muitos registros para esta consulta. Tente novamente mais tarde.')
            batch=await request(method,path,token=token,params={**(params or {}),'page':page,'per_page':100})
            if self._token()!=token: raise APIError('Sessão alterada. Atualize a página.',409)
            if isinstance(result,list): result.extend(rows(batch))
            else:
                for key in keys: result[key].extend(rows(batch[key]))
        return result

    async def _require_user(self, *, navigation=False) -> bool:
        valid=await self._validate_navigation_session() if navigation else await self._validate_session()
        if valid: return True
        # A transient auth-service failure is not a logout. Keep the current
        # navigation usable; any protected write is still authorized by Xano.
        if self.user_id > 0 and self._token(): return True
        self.notice=self.error_message or 'Entre na sua conta para continuar.'
        return False

    async def _load_media(self, per_page: int | None = None, *, prepare_catalog: bool = True):
        stamp=self._route_stamp()
        params={'per_page':per_page} if per_page else None
        result=await self._call('GET','/media',params=params)
        if stamp!=self._route_stamp(): return
        self._media={str(m['id']):m for m in rows(result)}
        if prepare_catalog:
            self.catalog_items=[present_media(m) for m in self._media.values()]

    async def _load_people(self):
        stamp=self._route_stamp()
        result=await self._call('GET','/profiles')
        if stamp!=self._route_stamp(): return
        self._profiles={str(p['user_id']):p for p in rows(result)}
        self.people=[self._person(uid) for uid in self._profiles]

    async def _load_reference(self):
        # Feed cards and the editor need raw references, not a second public
        # copy of the entire catalog (including all descriptions and details).
        await asyncio.gather(self._load_media(prepare_catalog=False),self._load_people())

    def _person(self, uid) -> dict[str,str]:
        p=self._profiles.get(str(uid),{})
        return dict(user_id=str(uid),username=str(p.get('username') or 'usuário'),
            display_name=str(p.get('display_name') or 'Usuário'),avatar_url=catalog.safe_url(p.get('avatar_url')),bio=str(p.get('bio') or ''))

    def _interaction(self, i: dict) -> dict[str,str]:
        result=present_media(self._media.get(str(i['media_id']),{'id':i['media_id']}))
        result.update(interaction_id=str(i.get('id') or ''),
            status={'planned':'Quero ver / ler','in_progress':'Em andamento','completed':'Concluído','dropped':'Abandonado'}.get(i['status'],i['status']),
            rating=str(i.get('rating') or 'Sem nota').replace('.',','),review=str(i.get('review') or ''),spoiler=str(bool(i.get('spoiler'))))
        return result

    async def _prepare_home_background(self):
        stamp = self._route_stamp()
        await self._validate_navigation_session()
        if stamp != self._route_stamp():
            return None
        if not self._navigation_scope:
            self._navigation_scope = uuid.uuid4().hex
        self._home_media_pending = True
        self._home_request_id += 1
        self.home_loading = True
        self.home_notice = ''
        return SocialState.load_home_background(self._home_request_id, self._visit_generation)

    @rx.event(background=True)
    async def load_home_background(self, request_id: int, generation: int):
        async with self:
            if (request_id != self._home_request_id or generation != self._visit_generation
                    or self.router.url.path.rstrip('/') != ''
                    or self._home_running_id == request_id or not self.home_loading):
                return
            stamp = self._route_stamp()
            self._home_running_id = request_id
            buffer = _HomeCatalogBuffer(self, stamp)
        updates = SocialState._home_updates(buffer)
        try:
            async for _ in updates:
                async with self:
                    if request_id != self._home_request_id or stamp != self._route_stamp():
                        return
                    if buffer.media_done and self._home_media_pending:
                        self._home_media_pending = False
                        if buffer.media_error is not None:
                            if buffer.media_error.status in (401, 403):
                                self._invalidate_navigation_reads()
                                self._forget_navigation_validation()
                            if buffer.media_error.status == 401:
                                self.home_loading = False
                                self._failure(buffer.media_error)
                                return
                        elif buffer.navigation_generation == self._navigation_generation:
                            self._media = deepcopy(buffer._media)
                            self.catalog_items = deepcopy(buffer.catalog_items)
                            for key, value in buffer._navigation_reads.items():
                                if value != buffer.cache_before.get(key) and value[0] > time.monotonic():
                                    if key not in self._navigation_reads and len(self._navigation_reads) >= 32:
                                        self._navigation_reads.pop(next(iter(self._navigation_reads)))
                                    self._navigation_reads[key] = deepcopy(value)
                    for name in _HOME_CATALOG_FIELDS:
                        value = getattr(buffer, name)
                        if value != getattr(self, name):
                            setattr(self, name, deepcopy(value))
                    if self.home_notice != buffer.notice:
                        self.home_notice = buffer.notice
        finally:
            await updates.aclose()
            async with self:
                if self._home_running_id == request_id:
                    self._home_running_id = 0
                if request_id == self._home_request_id and stamp == self._route_stamp():
                    self.home_loading = False

    @rx.event
    async def load_home(self):
        async for _ in self._home_updates():
            pass

    async def _home_updates(self):
        stamp=self._route_stamp()
        self.notice=''
        async def popular(kind):
            attribute = 'popular_movies' if kind == 'movie' else 'popular_series'
            if getattr(self, attribute) and kind in self._popular_loaded and kind != 'series': return
            items, errors = await catalog.search('', kind)
            if kind == 'series':
                highlights = await catalog.series_highlights()
                items = list({item['identity_key']: item for item in [*highlights, *items]}.values())
            if stamp!=self._route_stamp(): return
            if items:
                setattr(self, attribute, [present_media(m) for m in items])
                self._popular_loaded = [*self._popular_loaded, kind] if kind not in self._popular_loaded else self._popular_loaded
                self._popular_pages[kind] = 1
                self.popular_exhausted = [value for value in self.popular_exhausted if value != kind]
            if errors: self.notice = ' '.join(filter(None, [self.notice, *errors]))

        async def community():
            try: await self._load_media(per_page=20)
            except APIError as exc: self._failure(exc)

        pending = {asyncio.create_task(job) for job in (
            self._validate_navigation_session(), community(), popular('movie'), popular('series'), self._load_home_collections())}
        previous = None
        try:
            while pending:
                done, pending = await asyncio.wait(pending, timeout=0.15, return_when=asyncio.FIRST_COMPLETED)
                for job in done:
                    job.result()
                if stamp!=self._route_stamp(): return
                snapshot = (len(self.popular_movies), len(self.popular_series),
                            tuple(len(items) for items in self.home_collections.values()),
                            tuple(self.home_collection_errors))
                if done or snapshot != previous:
                    previous = snapshot
                    self.featured_items = (self.home_collections.get('movies_now') or self.popular_movies)[:2]
                    yield
        finally:
            for job in pending:
                job.cancel()
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)
        for kind, attribute in [('movie', 'popular_movies'), ('series', 'popular_series')]:
            if not getattr(self, attribute):
                setattr(self, attribute, [present_media(m) for m in self._media.values()
                                         if m.get('media_type') == kind][:12])
        self.featured_items = (self.home_collections.get('movies_now') or self.popular_movies)[:2]
        self.home_loaded=True
        yield

    async def _load_home_collections(self):
        stamp=self._route_stamp()
        # Bound requests so one slow or unavailable provider cannot erase other shelves.
        slots={provider: asyncio.Semaphore(limit) for provider, limit in
               [('tmdb', 2), ('book', 2), ('anime', 1)]}
        async def load(key):
            if self.home_collections.get(key): return
            kind = catalog.HOME_COLLECTIONS[key][0]
            async with slots['tmdb' if kind in ('movie', 'series') else kind]:
                try:
                    items=await catalog.home_collection(key)
                    if stamp!=self._route_stamp(): return
                    self.home_collections[key]=[present_media(m) for m in items]
                    self.home_collection_pages={**self.home_collection_pages,key:1}
                    if not items and key not in self.home_collection_exhausted:
                        self.home_collection_exhausted=[*self.home_collection_exhausted,key]
                    else:
                        self.home_collection_exhausted=[value for value in self.home_collection_exhausted if value != key]
                    self.home_collection_errors=[value for value in self.home_collection_errors if value != key]
                except (APIError, KeyError, TypeError, ValueError):
                    if stamp!=self._route_stamp(): return
                    if key not in self.home_collection_errors:
                        self.home_collection_errors=[*self.home_collection_errors,key]
        await asyncio.gather(*(load(key) for key in catalog.HOME_COLLECTIONS))

    @rx.event
    async def retry_home_collections(self):
        if self.busy or self.home_loading: return
        self.busy=True
        generation = self._visit_generation
        yield
        try:
            event = await self._prepare_home_background()
            if event is not None:
                yield event
        finally:
            if generation == self._visit_generation:
                self.busy=False

    @rx.event
    def show_home_catalog(self):
        self.search_active=False
        self.search_term=''
        self.submitted_query=''
        self._local_search_page=0
        self._local_search_has_more=False
        self.notice=''

    @rx.event
    async def more_popular(self, kind: str):
        if self.home_loading or kind not in ('movie', 'series') or kind in self.popular_exhausted or kind in self.popular_loading: return
        stamp=self._route_stamp()
        self.popular_loading=[*self.popular_loading,kind]
        try:
            yield
            recovering_series = kind == 'series' and kind not in self._popular_loaded
            page=self._popular_pages[kind]+1 if kind in self._popular_loaded else 1
            found,errors=await catalog.search('',kind,page)
            if stamp != self._route_stamp(): return
            attribute='popular_movies' if kind=='movie' else 'popular_series'
            current=getattr(self,attribute)
            if recovering_series and (errors or not found):
                self.notice = ' '.join(errors)
                return
            existing = {} if recovering_series else {item['key']: item for item in current}
            existing.update({item['identity_key']:present_media(item) for item in found})
            setattr(self,attribute,list(existing.values()))
            if found and kind not in self._popular_loaded: self._popular_loaded=[*self._popular_loaded,kind]
            if found and not errors: self._popular_pages[kind]=page
            if not recovering_series and not errors and len(existing) == len(current) and kind not in self.popular_exhausted:
                self.popular_exhausted=[*self.popular_exhausted,kind]
            self.notice=' '.join(errors)
        finally:
            self.popular_loading=[value for value in self.popular_loading if value != kind]

    @rx.event
    async def load_more_popular(self, kind: str, near_end: bool):
        if near_end is not True:
            return
        async for event in self.more_popular(kind):
            yield event

    @rx.event
    async def load_more_home_collection(self, key: str, near_end: bool):
        if (near_end is not True or key not in catalog.HOME_COLLECTIONS
                or key in self.home_collection_exhausted or key in self.home_collection_loading
                or self.router.url.path.rstrip('/') != '' or self.search_active):
            return
        stamp=self._route_stamp()
        self.home_collection_loading=[*self.home_collection_loading,key]
        self.notice=''
        try:
            page=self.home_collection_pages.get(key,1)+1
            found=await catalog.home_collection(key,page)
            if stamp != self._route_stamp(): return
            current=self.home_collections.get(key,[])
            existing={item['key']:item for item in current}
            existing.update({item['identity_key']:present_media(item) for item in found})
            additions=[item for item in existing.values() if item['key'] not in {row['key'] for row in current}]
            if additions:
                self.home_collections={**self.home_collections,key:list(existing.values())}
                self.home_collection_pages={**self.home_collection_pages,key:page}
                self.home_collection_exhausted=[value for value in self.home_collection_exhausted if value != key]
            elif key not in self.home_collection_exhausted:
                self.home_collection_exhausted=[*self.home_collection_exhausted,key]
            self.home_collection_errors=[value for value in self.home_collection_errors if value != key]
        except (APIError, KeyError, TypeError, ValueError) as exc:
            if stamp == self._route_stamp():
                if key not in self.home_collection_errors:
                    self.home_collection_errors=[*self.home_collection_errors,key]
                self.notice=str(exc)
        finally:
            self.home_collection_loading=[value for value in self.home_collection_loading if value != key]

    @rx.event
    def cover_failed(self, url: str):
        if url and url not in self.failed_covers:
            self.failed_covers = [*self.failed_covers, url]

    @rx.event
    def avatar_failed(self, url: str):
        if url and url not in self.failed_avatar_urls:
            self.failed_avatar_urls = [*self.failed_avatar_urls, url]

    @rx.event
    async def browse_category(self, kind: str):
        if kind not in catalog.TYPES and kind != 'all': return
        async for event in self.search({'query': '', 'kind': kind}):
            yield event

    @rx.event
    def open_featured(self, source: str, identifier: str, kind: str):
        return rx.redirect('/obra?'+urlencode({'external_source':source,'external_id':identifier,'media_type':kind}))

    @rx.event
    def open_recommendation(self, source: str, identifier: str):
        kind=str(self._selected_raw.get('media_type',''))
        return rx.redirect('/obra?'+urlencode({'external_source':source,'external_id':identifier,'media_type':kind}))

    @rx.event
    async def search(self, form: dict):
        if self.busy: return
        self.busy=True; self.notice=''; self.search_page=1
        self._local_search_page=0; self._local_search_has_more=False
        self.search_term=str(form.get('query',self.search_term)).strip()[:200]
        self.submitted_query=self.search_term
        self.search_type='all' if self.submitted_query else str(form.get('kind','all'))
        if self.search_type not in ('all', *catalog.TYPES): self.search_type='all'
        self.search_active=True; self.has_more_results=True
        self._results={}; self.search_results=[]
        stamp=self._search_stamp()
        yield
        query_task = None
        local_task = None
        try:
            # Search providers and saved references can load together. Joining the
            # existing navigation read keeps saved works without a duplicate GET.
            query_task = asyncio.create_task(catalog.search(self.search_term,self.search_type))
            local_task = (asyncio.create_task(self._call('GET','/media',params={
                'search':catalog.search_query(self.submitted_query),'page':1,'per_page':50},paginate=False))
                if self.submitted_query else None)
            if self._home_media_pending and self.router.url.path.rstrip('/') == '':
                try:
                    await self._load_media(per_page=20)
                except APIError as exc:
                    if stamp == self._search_stamp():
                        self._failure(exc)
                if stamp != self._search_stamp(): return
                self._home_media_pending = False
            found,errors=await query_task
            if stamp!=self._search_stamp(): return
            local=[]; local_errors=[]
            if local_task is not None:
                try:
                    local=rows(await local_task)
                    self._local_search_page=1
                    self._local_search_has_more=len(local)==50
                    local=[item for item in local if catalog.title_score(self.submitted_query,item)>0]
                except APIError as exc:
                    if stamp!=self._search_stamp(): return
                    local_errors.append('Catálogo local: '+str(exc))
                    self._local_search_has_more=True
            if errors and not self.submitted_query:
                try:
                    cached=await self._call('GET','/media',params={'per_page':50},paginate=False)
                    if stamp!=self._search_stamp(): return
                    query=self.submitted_query
                    found.extend(item for item in rows(cached)
                        if (not query or catalog.title_score(query,item) > 0)
                        and self.search_type in ('all',item.get('media_type')))
                except APIError:
                    pass
            self._results={m['identity_key']:m for m in found}
            self._results.update({m['identity_key']:m for m in local if m.get('identity_key')})
            for m in self._media.values():
                if (not self.submitted_query or catalog.title_score(self.submitted_query,m) > 0) and self.search_type in ('all',m['media_type']):
                    self._results[m['identity_key']]=m
            self.search_results=[present_media(m) for m in catalog.relevant_results(self.submitted_query,list(self._results.values()))]
            self.has_more_results=bool(found) or bool(errors) or self._local_search_has_more
            messages=[*errors,*local_errors]
            self.notice=' '.join(messages) or ('Nenhum resultado encontrado.' if not self.search_results else '')
        finally:
            if query_task is not None and not query_task.done():
                query_task.cancel()
                await asyncio.gather(query_task, return_exceptions=True)
            if local_task is not None and not local_task.done():
                local_task.cancel()
                await asyncio.gather(local_task, return_exceptions=True)
            if stamp==self._search_stamp(): self.busy=False

    @rx.event
    async def more_results(self):
        if self.busy: return
        stamp=self._search_stamp()
        self.busy=True; yield
        provider_task=None; local_task=None
        try:
            provider_task=asyncio.create_task(catalog.search(self.submitted_query,self.search_type,self.search_page+1))
            local_task=(asyncio.create_task(self._call('GET','/media',params={
                'search':catalog.search_query(self.submitted_query),'page':self._local_search_page+1,
                'per_page':50},paginate=False)) if self._local_search_has_more and self.submitted_query else None)
            found,errors=await provider_task
            if stamp!=self._search_stamp(): return
            local=[]; local_errors=[]
            if local_task is not None:
                try:
                    local=rows(await local_task)
                    self._local_search_page+=1
                    self._local_search_has_more=len(local)==50
                    local=[item for item in local if catalog.title_score(self.submitted_query,item)>0]
                except APIError as exc:
                    if stamp!=self._search_stamp(): return
                    local_errors.append('Catálogo local: '+str(exc))
            self._results.update({m['identity_key']:m for m in found})
            self._results.update({m['identity_key']:m for m in local if m.get('identity_key')})
            self.search_results=[present_media(m) for m in catalog.relevant_results(self.submitted_query,list(self._results.values()))]
            if found or not errors: self.search_page+=1
            self.has_more_results=bool(found) or bool(errors) or self._local_search_has_more
            self.notice=' '.join(errors) or ('Não há mais resultados.' if not found else '')
            if local and not errors: self.notice=''
            elif local_errors and not errors: self.notice=' '.join(local_errors)
        finally:
            for task in (provider_task,local_task):
                if task is not None and not task.done():
                    task.cancel()
                    await asyncio.gather(task,return_exceptions=True)
            if stamp==self._search_stamp(): self.busy=False

    @rx.event
    async def open_result(self, key: str):
        item=self._results.get(key)
        if not item: return
        try:
            internal_id=int(item.get('id') or 0)
        except (TypeError,ValueError):
            internal_id=0
        if internal_id>0: return rx.redirect('/obra/'+str(internal_id))
        return rx.redirect('/obra?'+urlencode({k:item[k] for k in ('external_source','external_id','media_type')}))

    @rx.event
    async def load_external_media(self):
        async for _ in self._media_updates(True): pass

    @rx.event
    async def load_media(self):
        async for _ in self._media_updates(False): pass

    async def _media_updates(self, external: bool):
        self._media_generation+=1
        generation=self._media_generation; route=self._route_stamp()
        def current():
            return generation==self._media_generation and route==self._route_stamp()
        self._saved_interaction={}
        self.interaction_saved=False; self.review_editor_open=True
        self.media_details_loading=False; self.media_interaction_loading=False; self.media_details_error=''
        self.notice=''; self._selected_raw={}
        self.recommendations=[]
        self.availability=[]
        self.community_reviews=[]
        self.selected={'id':'','title':'','kind':'','year':'','cover':'','description':'','details':'','source':'','external_id':'','backdrop':''}
        self.selected_status='planned'; self.selected_rating='0'; self.selected_review=''; self.selected_spoiler=False
        self.selected_list_status=''; self.list_status_error=''
        self.list_status_loading=False
        self._list_status_generation+=1
        self.trailers=[]
        if external:
            params=self.router.url.query_parameters
            item=catalog.media(str(params.get('external_source','')),str(params.get('media_type','')),
                               str(params.get('external_id','')),'Sem título')
            detail=catalog.detail(item)
        else:
            identifier=self.router.url.path.rstrip('/').rsplit('/',1)[-1]
            if not identifier.isdigit(): return
            detail=self._call('GET',f'/media/{identifier}')
        try:
            detail_result,authenticated=await asyncio.gather(detail,self._validate_navigation_session(),return_exceptions=True)
            if not current(): return
            if isinstance(detail_result,APIError): raise detail_result
            if isinstance(detail_result,Exception):
                raise APIError('A fonte de catálogo está indisponível no momento.') from detail_result
            self._selected_raw=detail_result
            self.selected=present_media(self._selected_raw)
            self._restore_guest_rating()
            self.media_details_loading=True
            self.media_interaction_loading=authenticated is True
            yield
            async def personal():
                try:
                    if external: await self._load_external_interaction(authenticated is True)
                    else: await self._load_personal_interaction(str(identifier),authenticated is True)
                finally:
                    if current(): self.media_interaction_loading=False
                if current() and authenticated is True and self._selected_raw.get('id'):
                    await self._load_selected_list_status(int(self._selected_raw['id']))
            jobs={asyncio.create_task(job) for job in (
                personal(),
                self._prepare_default_lists(authenticated is True),self._load_trailers(),
                self._load_availability(),self._load_recommendations(),self._load_community_reviews())}
            try:
                while jobs:
                    done,jobs=await asyncio.wait(jobs,return_when=asyncio.FIRST_COMPLETED)
                    for job in done:
                        try: job.result()
                        except APIError as exc:
                            if current(): self.media_details_error=str(exc)
                    if not current(): return
                    yield
            finally:
                for job in jobs: job.cancel()
                if jobs: await asyncio.gather(*jobs,return_exceptions=True)
                if current(): self.media_details_loading=False
        except APIError as exc:
            if current(): self._failure(exc)

    async def _load_personal_interaction(self, identifier: str, authenticated: bool):
        stamp=self._media_stamp(); owner=self.user_id
        generation=self._interaction_generation
        self.selected_status='planned'; self.selected_rating='0'
        self.selected_review=''; self.selected_spoiler=False
        self.interaction_saved=False; self.review_editor_open=True
        self._saved_interaction={}
        if not authenticated:
            self._restore_guest_rating()
            return
        result=await self._call('GET','/interactions')
        if (stamp!=self._media_stamp() or owner!=self.user_id
                or generation!=self._interaction_generation): return
        for interaction in rows(result):
            if interaction.get('media_id')==int(identifier):
                self.selected_status=interaction['status']
                self.selected_rating=normalize_rating(interaction.get('rating') or 0)
                self.selected_review=str(interaction.get('review') or '')
                self.selected_spoiler=bool(interaction.get('spoiler'))
                self.interaction_saved=True
                self.review_editor_open=False
                self._saved_interaction=dict(user_id=self.user_id, media_id=int(identifier),
                    status=self.selected_status, rating=float(self.selected_rating),
                    review=self.selected_review, spoiler=self.selected_spoiler)
                break

    async def _load_external_interaction(self, authenticated: bool):
        if not authenticated:
            return
        self.selected_status='planned'; self.selected_rating='0'
        self.selected_review=''; self.selected_spoiler=False
        self.interaction_saved=False; self.review_editor_open=True
        self._saved_interaction={}
        stamp=self._media_stamp(); identity=self._selected_raw['identity_key']
        found=rows(await self._call('GET','/media',params={'identity_key':identity}))
        if stamp!=self._media_stamp():
            return
        matching=next((item for item in found if item.get('identity_key')==identity),None)
        if matching:
            mid=int(matching['id'])
            self._selected_raw['id']=mid
            self.selected['id']=str(mid)
            await self._load_personal_interaction(str(mid),True)

    async def _load_recommendations(self):
        stamp=self._media_stamp(); item=deepcopy(self._selected_raw)
        if not self._selected_raw.get('external_source'):
            self.recommendations=[]
            return
        try:
            result=[present_media(row) for row in await catalog.recommendations(item)]
            if stamp==self._media_stamp(): self.recommendations=result
        except APIError as exc:
            if stamp==self._media_stamp():
                self.recommendations=[]; self.media_details_error=str(exc)

    async def _load_community_reviews(self):
        stamp=self._media_stamp(); item=deepcopy(self._selected_raw)
        try:
            result=await catalog.reviews(item)
            if stamp==self._media_stamp(): self.community_reviews=result
        except APIError as exc:
            if stamp==self._media_stamp():
                self.community_reviews=[]; self.media_details_error=str(exc)

    async def _persist_selected(self) -> int:
        if not self._selected_raw: raise APIError('Escolha uma obra no catálogo.')
        stamp=self._media_stamp(); item=deepcopy(self._selected_raw)
        if self._selected_raw.get('id'):
            mid=int(self._selected_raw['id'])
            identity=self._selected_raw.get('identity_key')
            if not identity:
                return mid
            record=await self._call('GET',f'/media/{mid}')
            if stamp!=self._media_stamp(): raise APIError('A obra mudou. Confira a ficha novamente.',409)
            if not isinstance(record,dict): raise APIError('Não foi possível confirmar a identidade da obra.')
            if record.get('identity_key')==identity:
                return mid
            self._selected_raw['id']=0
            self.selected['id']=''
        payload={k:item[k] for k in ('external_source','external_id','media_type','title','description','cover_url','year','details')}
        result=await self._call('POST','/media',payload)
        if stamp!=self._media_stamp(): raise APIError('A obra mudou. Confira a ficha novamente.',409)
        self._selected_raw=result; self.selected=present_media(result)
        return int(result['id'])

    async def _ensure_default_lists(self):
        """Repair and create default lists when an account accesses its lists."""
        if os.getenv('DEFAULT_LIST_IDENTITY_ENABLED','false').lower()=='true':
            return await self._ensure_identified_default_lists()
        stamp=self._route_stamp()
        def check():
            if stamp!=self._route_stamp(): raise APIError('A página mudou. Atualize suas listas.',409)
        existing=rows(await self._call('GET','/lists'))
        check()
        by_title={str(item.get('title') or '').casefold():item for item in existing}
        for old in existing:
            old_title=str(old.get('title') or '').casefold()
            repair=BROKEN_DEFAULT_LISTS.get(old_title)
            if repair:
                check()
                title,description=repair
                result=await self._call('PUT',f"/lists/{int(old['id'])}",dict(
                    title=title,description=description,
                    is_public=old.get('is_public',True)))
                check()
                if not isinstance(result,dict) or not result.get('id'):
                    raise APIError('Não foi possível corrigir suas listas padrão.')
                by_title.pop(old_title,None)
                by_title[title.casefold()]=result
        for title,description in DEFAULT_MEDIA_LISTS:
            check()
            if title.casefold() not in by_title:
                result=await self._call('POST','/lists',dict(
                    title=title,description=description,is_public=True))
                check()
                if not isinstance(result,dict) or not result.get('id'):
                    raise APIError('Não foi possível preparar suas listas padrão.')
                by_title[title.casefold()]=result
        self.quick_lists=[dict(id=str(by_title[title.casefold()]['id']),title=title)
                          for title,_ in DEFAULT_MEDIA_LISTS]

    async def _ensure_identified_default_lists(self):
        """Use server-owned default identity after the backend migration."""
        stamp=self._route_stamp(); owner=self.user_id
        def check():
            if stamp!=self._route_stamp() or owner!=self.user_id:
                raise APIError('A conta mudou. Atualize suas listas.',409)
        existing=rows(await self._call('GET','/lists'))
        check()
        prepared=[]
        for kind,(title,description) in zip(('planned','completed'),DEFAULT_MEDIA_LISTS):
            key=f'{owner}:{kind}'
            matches=[item for item in existing if item.get('default_key')==key
                     and str(item.get('user_id'))==str(owner)]
            if len(matches)>1: raise APIError('Suas listas padrão precisam de revisão.',409)
            check()
            result=matches[0] if matches else await self._call('POST','/lists',dict(
                title=title,description=description,is_public=True,default_kind=kind))
            check()
            if (not isinstance(result,dict) or not result.get('id')
                    or result.get('default_key')!=key or str(result.get('user_id'))!=str(owner)):
                raise APIError('Não foi possível preparar suas listas padrão.')
            prepared.append(dict(id=str(result['id']),title=title))
        self.quick_lists=prepared

    async def _prepare_default_lists(self, authenticated: bool):
        stamp=self._route_stamp()
        self.quick_lists=[]
        if not authenticated and not (self.user_id>0 and self._token()):
            return
        try:
            await self._ensure_default_lists()
        except APIError as exc:
            if stamp==self._route_stamp(): self._failure(exc)

    @rx.event
    async def save_interaction(self, form: dict):
        if self.interaction_saving: return
        self.interaction_saving=True
        try:
            return await self._save_interaction(form)
        finally:
            self.interaction_saving=False

    @rx.event
    async def submit_interaction(self, form: dict):
        if self.interaction_saving: return
        self.interaction_saving=True
        try:
            yield
            result=await self._save_interaction(form)
            if result: yield result
        finally:
            self.interaction_saving=False

    @rx.event
    def edit_interaction(self):
        if not self.interaction_saving:
            self.review_editor_open=True
            self.notice=''

    async def _save_interaction(self, form: dict):
        stamp=self._media_stamp()
        try:
            if form.get('media_key') is not None and form['media_key']!=self._selected_raw.get('identity_key'):
                self.notice='A obra mudou. Confira a ficha antes de enviar a avaliação.'
                return
            rating=float(normalize_rating(form.get('rating') or 0))
            status=form.get('status',self.selected_status)
            if status not in ('planned','in_progress','completed','dropped'):
                self.notice='Escolha um status válido.'; return
            payload=dict(media_id=int(self._selected_raw.get('id') or 0), status=status,
                rating=rating,review=str(form.get('review') or '').strip(),
                spoiler=form.get('spoiler') in ('on','true',True))
            if not payload['review']:
                self.notice='Escreva sua avaliação antes de enviar.'
                return
            if dict(user_id=self.user_id,**payload)==self._saved_interaction:
                self.selected_status=status; self.selected_rating=normalize_rating(rating)
                self.selected_review=payload['review']; self.selected_spoiler=payload['spoiler']
                self.interaction_saved=True; self.review_editor_open=False
                self.notice='Sua avaliação já está salva.'
                return
            if not await self._require_user(): return rx.redirect('/login')
            if stamp!=self._media_stamp(): return
            self.selected_status=status; self.selected_rating=normalize_rating(rating)
            self.selected_review=payload['review']; self.selected_spoiler=payload['spoiler']
            self._interaction_generation+=1
            mid=await self._persist_selected()
            if stamp!=self._media_stamp(): return
            payload['media_id']=mid
            try: await self._call('PUT','/interactions',payload)
            finally: self._interaction_generation+=1
            if stamp!=self._media_stamp(): return
            self._saved_interaction=dict(user_id=self.user_id,**payload)
            self.interaction_saved=True; self.review_editor_open=False
            self.notice='Sua avaliação foi salva com sucesso.'
        except ValueError:
            if stamp==self._media_stamp(): self.notice='Escolha uma nota de 0,5 a 5, em passos de 0,5, ou 0 para remover a nota.'
        except APIError as exc:
            if stamp==self._media_stamp(): self._failure(exc)

    def _confirmed_list_status(self, result, mid: int) -> str:
        if (not isinstance(result,dict) or 'status' not in result
                or str(result.get('user_id'))!=str(self.user_id)
                or str(result.get('media_id'))!=str(mid)
                or result['status'] not in (None,'watched','want_to_watch')):
            raise APIError('Não foi possível confirmar o estado da lista. Atualize a ficha.')
        return result['status'] or ''

    def _apply_list_status(self, mid: int, status: str):
        self.selected_list_status=status
        if status:
            self.selected_status={'watched':'completed','want_to_watch':'planned'}[status]
            if (self._saved_interaction.get('user_id')==self.user_id
                    and self._saved_interaction.get('media_id')==mid):
                self._saved_interaction={**self._saved_interaction,'status':self.selected_status}
        key=self.selected_list.get('default_key','')
        kinds={f'{self.user_id}:planned':'want_to_watch',f'{self.user_id}:completed':'watched'}
        if self.owns_list and key in kinds:
            items=[row for row in self.list_items if row['id']!=str(mid)]
            if status==kinds[key]:
                items.append(present_media(self._selected_raw))
            self.list_items=items

    async def _load_selected_list_status(self, mid: int):
        stamp=self._media_stamp(); owner=self.user_id
        self._list_status_generation+=1; generation=self._list_status_generation
        self.list_status_loading=True; self.list_status_error=''
        def current():
            return stamp==self._media_stamp() and owner==self.user_id and generation==self._list_status_generation
        try:
            result=await self._call('GET',f'/media-list-status/{mid}')
            if current(): self._apply_list_status(mid,self._confirmed_list_status(result,mid))
        except APIError as exc:
            if current(): self.list_status_error=str(exc); self._failure(exc)
        finally:
            if current(): self.list_status_loading=False

    @rx.event
    async def quick_add(self, status: str, rating: float = 0, list_title: str = ''):
        if self.list_status_saving or self.list_item_saving: return
        stamp=self._media_stamp(); owner=self.user_id
        try: rating=float(normalize_rating(rating))
        except ValueError:
            self.notice='Escolha uma nota em passos de 0,5.'
            return
        if status not in ('planned','completed') or not 0<=rating<=5:
            self.notice='Ação inválida.'
            return
        if rating>0 and not self.selected_review.strip():
            self.notice='Escreva sua avaliação antes de enviar uma nota.'
            return
        if list_title not in {title for title,_ in DEFAULT_MEDIA_LISTS}:
            self.notice='Escolha uma lista válida.'
            return
        self.list_status_saving=True
        self._list_status_generation+=1
        self.list_status_loading=False; self.list_status_error=''
        yield
        def current():
            return stamp==self._media_stamp() and owner==self.user_id
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not current(): return
            mid=await self._persist_selected()
            if not current(): return
            path=f'/media-list-status/{mid}'
            result=await self._call('GET',path)
            if not current(): return
            confirmed=self._confirmed_list_status(result,mid)
            self._apply_list_status(mid,confirmed)
            desired={'planned':'want_to_watch','completed':'watched'}[status]
            desired=None if confirmed==desired else desired
            result=await self._call('PUT',path,{'status':desired})
            if not current(): return
            self._apply_list_status(mid,self._confirmed_list_status(result,mid))
            self.notice='Listas atualizadas.'
        except APIError as exc:
            if current(): self.list_status_error=str(exc); self._failure(exc)
        finally:
            self.list_status_saving=False

    @rx.event
    async def load_library(self):
        self.library=[]; self.notice=''
        self._library_generation+=1
        self._library_cursor=0; self.library_error=''; self.library_has_more=False
        self.library_loading=False; self._library_retry_at=0.0
        self.library_paginated=os.getenv('LIBRARY_PAGINATION_ENABLED','false').lower()=='true'
        if not await self._require_user(navigation=True): return rx.redirect('/login')
        stamp=self._route_stamp()
        self._library_owner=self._token()
        if self.library_paginated:
            self.library_has_more=True
            await self._load_library_page()
            return
        try:
            await self._load_media()
            if stamp!=self._route_stamp(): return
            result=await self._call('GET','/interactions')
            if stamp==self._route_stamp(): self.library=[self._interaction(i) for i in rows(result)]
        except APIError as exc:
            if stamp==self._route_stamp(): self._failure(exc)

    async def _load_library_page(self):
        if self.library_loading or not self.library_has_more:
            return
        if self._token()!=self._library_owner or self.router.url.path.rstrip('/')!='/biblioteca':
            return
        if time.monotonic()<self._library_retry_at:
            return
        generation=self._library_generation
        token=self._token(); owner=self.user_id; cursor=self._library_cursor
        route=self.router.url.path
        def current():
            return (generation==self._library_generation and token==self._token()
                    and owner==self.user_id and route==self.router.url.path)
        self.library_loading=True; self.library_error=''
        try:
            data=await self._call('GET','/library',params={'after_id':cursor},paginate=False)
            if not current(): return
            if (not isinstance(data,dict) or not isinstance(data.get('items'),list)
                    or type(data.get('has_more')) is not bool or len(data['items'])>20):
                raise ValueError('Invalid library page')
            page=data['items']; previous=cursor; additions=[]
            seen={item['id'] for item in self.library}
            for item in page:
                if (not isinstance(item,dict) or type(item.get('id')) is not int
                        or item['id']<=previous or item.get('user_id')!=owner
                        or type(item.get('media_id')) is not int or item['media_id']<=0
                        or item.get('status') not in ('planned','in_progress','completed','dropped')):
                    raise ValueError('Invalid library item')
                previous=item['id']
                media=present_media({'id':item['media_id'],'title':item.get('media_title') or 'Obra indisponível',
                                     'media_type':item.get('media_type'),'cover_url':item.get('media_cover_url'),
                                     'year':item.get('media_year')})
                media.update(status={'planned':'Quero ver / ler','in_progress':'Em andamento',
                    'completed':'Concluído','dropped':'Abandonado'}[item['status']],
                    rating=str(item.get('rating') or 'Sem nota').replace('.',','),
                    review=str(item.get('review') or ''),spoiler=str(bool(item.get('spoiler'))))
                if media['id'] not in seen:
                    additions.append(media); seen.add(media['id'])
            if data['has_more'] and len(page)!=20:
                raise ValueError('Invalid library continuation')
            self.library=self.library+additions
            self._library_cursor=previous; self.library_has_more=data['has_more']
        except (ValueError,TypeError):
            if current(): self.library_error='Não foi possível carregar a biblioteca. Tente novamente.'
        except APIError as exc:
            if current():
                if exc.status in (401,403):
                    self._reset_personal()
                    self._failure(exc)
                else:
                    self.library_error=str(exc)
                    if exc.status==429:
                        self._library_retry_at=time.monotonic()+max(1,exc.retry_after or 30)
        finally:
            if generation==self._library_generation: self.library_loading=False

    @rx.event
    async def show_more_library(self):
        if not self.library_paginated:
            self.visible_count+=20
            return
        if self.library_loading: return
        # Yield feedback before doing the bounded read, keeping existing cards usable.
        self.library_loading=True
        yield
        self.library_loading=False
        await self._load_library_page()

    @rx.event
    async def load_community(self):
        stamp=self._route_stamp()
        follow_generation=self._follow_generation
        self.following_ids=[]
        self.notice=''
        await self._validate_navigation_session()
        if stamp!=self._route_stamp(): return
        try: await self._load_people()
        except APIError as exc:
            if stamp==self._route_stamp(): self._failure(exc)
        if stamp!=self._route_stamp(): return
        if self.user_id:
            try:
                data=await self._call('GET',f'/profiles/{self.user_id}')
                if stamp!=self._route_stamp() or follow_generation!=self._follow_generation: return
                self.following_ids=[str(f['followed_id']) for f in data['following']]
            except APIError as exc:
                if exc.status!=404: self._failure(exc)

    @rx.event
    async def load_profile(self):
        async for event in self._profile_updates():
            if event is not None: return event

    async def _profile_updates(self):
        self._profile_generation+=1
        generation=self._profile_generation
        follow_generation=self._follow_generation
        self.notice=''; self.profile_activity=[]; self.followers=[]; self.following=[]
        self.profile_stats=''; self.following_ids=[]
        self.profile_counts={'followers':0,'following':0,'activities':0}
        self.profile_activity_error=''; self.profile_people_error=''
        self.profile_activity_loading=False; self.profile_people_loading=False
        self.profile={'user_id':'','username':'','display_name':'','bio':'','avatar_url':'','banner_url':''}
        await self._validate_navigation_session()
        if generation!=self._profile_generation: return
        route_id=self.router.url.path.rstrip('/').rsplit('/',1)[-1]
        uid=str(route_id if route_id.isdigit() else self.user_id)
        if not uid.isdigit() or int(uid)==0:
            yield rx.redirect('/login')
            return
        route=self.router.url.path
        token=self._token()
        def current():
            return (generation==self._profile_generation
                    and self.router.url.path==route and self._token()==token)
        self.profile={'user_id':uid,'username':'','display_name':'','bio':'','avatar_url':'','banner_url':''}
        try:
            data=await self._call('GET',f'/profiles/{uid}')
            if not current(): return
            self.profile={k:str(v or '') for k,v in data['profile'].items()}
            self.profile_counts={'followers':len(data['followers']),'following':len(data['following']),
                                 'activities':len(data['interactions'])}
            if int(uid)==self.user_id and follow_generation==self._follow_generation:
                self.following_ids=[str(f['followed_id']) for f in data['following']]
            completed=sum(i['status']=='completed' for i in data['interactions'])
            self.profile_stats=f"{completed} obras concluídas · {len(data['followers'])} seguidores · {len(data['following'])} seguindo"
        except APIError as exc:
            if not current(): return
            if exc.status==404 and int(uid)==self.user_id: self.notice='Complete seu perfil para participar da comunidade.'
            else: self._failure(exc)
            return
        self.profile_activity_loading=bool(data['interactions']); self.profile_people_loading=True
        # Publish identity and exact counts before requesting optional references.
        yield

        async def people():
            profiles=rows(await self._call('GET','/profiles'))
            own=data if int(uid)==self.user_id or not self.user_id else await self._call('GET',f'/profiles/{self.user_id}')
            return profiles,own

        jobs={asyncio.create_task(people()):'people'}
        # The profile contract already supplies all activity rows. An empty
        # activity list needs no catalog references, even for large catalogs.
        if data['interactions']:
            jobs[asyncio.create_task(self._call('GET','/media'))]='activity'
        try:
            while jobs:
                done,_=await asyncio.wait(jobs,return_when=asyncio.FIRST_COMPLETED)
                for job in done:
                    section=jobs.pop(job)
                    try:
                        result=job.result()
                        if not current(): continue
                        if section=='activity':
                            self._media={str(m['id']):m for m in rows(result)}
                            self.profile_activity=[self._interaction(i) for i in data['interactions']]
                        else:
                            profiles,own=result
                            self._profiles={str(p['user_id']):p for p in profiles}
                            self.followers=[self._person(i['follower_id']) for i in data['followers']]
                            self.following=[self._person(i['followed_id']) for i in data['following']]
                            if follow_generation==self._follow_generation:
                                self.following_ids=[str(f['followed_id']) for f in own['following']] if self.user_id else []
                    except APIError as exc:
                        if current():
                            if section=='activity': self.profile_activity_error=str(exc)
                            else: self.profile_people_error=str(exc)
                            if exc.status in (401,403): self._failure(exc)
                    finally:
                        if current():
                            if section=='activity': self.profile_activity_loading=False
                            else: self.profile_people_loading=False
                if current(): yield
        finally:
            for job in jobs: job.cancel()
            if jobs: await asyncio.gather(*jobs,return_exceptions=True)
            if current():
                self.profile_activity_loading=False; self.profile_people_loading=False

    @rx.event
    def set_profile_editor_open(self, value: bool):
        if value: self.notice=''
        self.profile_editor_open=bool(value)

    @rx.event
    def start_profile_saving(self, form: dict):
        """Liga o carregamento do botão antes de `save_profile` (mesmo `on_submit`)."""
        self.profile_saving=True

    @rx.event
    async def save_profile(self, form: dict):
        try:
            return await self._save_profile(form)
        finally:
            self.profile_saving=False

    async def _save_profile(self, form: dict):
        if not await self._require_user(): return rx.redirect('/login')
        username=str(form.get('username','')).strip().lower()
        if not re.fullmatch(r'[a-z0-9_]{3,30}',username): self.notice='Nome de usuário inválido.'; return
        avatar='' if self.profile_avatar_remove_requested else str(self.profile.get('avatar_url','')).strip()
        banner='' if self.profile_banner_remove_requested else str(self.profile.get('banner_url','')).strip()
        owner=self.user_id; token=self._token()
        try:
            if self._profile_avatar_path:
                if not self._profile_avatar_uploaded_url:
                    content=Path(self._profile_avatar_path).read_bytes()
                    uploaded=await upload_profile_image(owner_id=owner,content=content,mime=self.profile_avatar_mime)
                    if self._token()!=token or self.user_id!=owner:
                        self.notice='A sessão mudou durante o envio. A foto anterior foi preservada.'
                        return
                    self._profile_avatar_uploaded_url=uploaded.secure_url
                avatar=self._profile_avatar_uploaded_url
            if self._profile_banner_content:
                # O banner vai direto da memória para o Cloudinary; a URL recebida
                # é reaproveitada se o PUT falhar, evitando reenvio duplicado.
                if not self._profile_banner_uploaded_url:
                    uploaded=await upload_profile_banner_image(owner_id=owner,
                        content=self._profile_banner_content,mime=self.profile_banner_mime)
                    if self._token()!=token or self.user_id!=owner:
                        self.notice='A sessão mudou durante o envio. O banner anterior foi preservado.'
                        return
                    self._profile_banner_uploaded_url=uploaded.secure_url
                banner=self._profile_banner_uploaded_url
            result=await self._call('PUT','/profile',dict(username=username,display_name=str(form.get('display_name','')).strip(),
                bio=str(form.get('bio','')).strip(),avatar_url=avatar,banner_url=banner))
            if self._token()!=token or self.user_id!=owner: return
            self.profile={k:str(v or '') for k,v in result.items()}; self.user_name=username; self.notice='Perfil atualizado.'
            self._discard_profile_avatar()
            self.profile_avatar_remove_requested=False
            self._discard_profile_banner()
            self.profile_banner_remove_requested=False
            self.profile_editor_open=False
        except APIError as exc: self._failure(exc)

    @rx.event
    def start_profile_avatar_staging(self):
        self.profile_avatar_staging=True; self.notice=''

    @rx.event
    def start_profile_banner_staging(self):
        self.profile_banner_staging=True; self.notice=''

    @rx.event
    async def stage_profile_avatar(self, files: list[rx.UploadFile]):
        try:
            return await self._stage_profile_avatar(files)
        finally:
            self.profile_avatar_staging=False

    async def _stage_profile_avatar(self, files: list[rx.UploadFile]):
        if not await self._require_user(): return rx.redirect('/login')
        if not self.owns_profile:
            self.notice='Somente o dono do perfil pode trocar a foto.'; return
        if len(files)!=1:
            self.notice='Selecione uma imagem para a foto de perfil.'; return
        content=await files[0].read(UPLOAD_READ_LIMIT)
        match=next(((ext,mime) for signature,ext,mime in ((b'\x89PNG\r\n\x1a\n','png','image/png'),
            (b'\xff\xd8\xff','jpg','image/jpeg'),(b'GIF87a','gif','image/gif'),
            (b'GIF89a','gif','image/gif'),(b'RIFF','webp','image/webp')) if content.startswith(signature)),None)
        if match and match[0]=='webp' and content[8:12]!=b'WEBP': match=None
        if not match or not 0<len(content)<=5*1024*1024:
            self.notice='Envie uma imagem PNG, JPG, WEBP ou GIF válida de até 5 MB.'; return
        self._discard_profile_avatar()
        self.profile_avatar_remove_requested=False
        extension,mime=match
        relative=f'profiles/staged-avatar-{uuid.uuid4().hex}.{extension}'
        path=rx.get_upload_dir()/relative
        path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(content)
        self._profile_avatar_path=str(path); self.profile_avatar_filename=path.name; self.profile_avatar_mime=mime
        self.profile_avatar_preview=relative
        self.notice=''
        return rx.clear_selected_files('profile_avatar_upload')

    def _discard_profile_avatar(self):
        if self._profile_avatar_path: Path(self._profile_avatar_path).unlink(missing_ok=True)
        self._profile_avatar_path=''; self.profile_avatar_filename=''; self.profile_avatar_mime=''
        self._profile_avatar_uploaded_url=''; self.profile_avatar_preview=''

    @rx.event
    def remove_staged_profile_avatar(self):
        self._discard_profile_avatar()
        self.notice='Seleção de foto removida.'

    @rx.event
    def request_profile_avatar_removal(self):
        if not self.owns_profile:
            self.notice='Somente o dono do perfil pode trocar a foto.'
            return
        self.profile_avatar_remove_requested=not self.profile_avatar_remove_requested
        self.notice='A foto atual será removida ao salvar.' if self.profile_avatar_remove_requested else 'Remoção da foto cancelada.'

    @rx.var
    def profile_banner_src(self) -> str:
        """Exibe o banner persistido; URLs locais legadas valem apenas para leitura."""
        stored = self.profile.get('banner_url', '')
        try:
            parsed = urlsplit(stored)
            if parsed.hostname in ('localhost', '127.0.0.1', '::1') and not (
                parsed.username or parsed.password or parsed.query or parsed.fragment
            ):
                owner_id = self.profile.get('user_id', '')
                match = re.fullmatch(
                    r'.*/_upload/(profiles/([0-9]+)/banner-[0-9a-f]+\.(?:png|jpg|webp|gif))',
                    parsed.path,
                )
                if match and match[2] == owner_id and (rx.get_upload_dir() / match[1]).is_file():
                    return f"{Endpoint.UPLOAD.get_url().rstrip('/')}/{match[1]}"
        except ValueError:
            return ''
        return catalog.safe_url(stored)

    @rx.event
    async def stage_profile_banner(self, files: list[rx.UploadFile]):
        """Valida e prepara o banner em memória; o envio ao Cloudinary ocorre ao salvar."""
        try:
            return await self._stage_profile_banner(files)
        finally:
            self.profile_banner_staging=False

    async def _stage_profile_banner(self, files: list[rx.UploadFile]):
        if not await self._require_user(): return rx.redirect('/login')
        if not self.owns_profile:
            self.notice='Somente o dono do perfil pode trocar o banner.'; return
        if len(files)!=1:
            self.notice='Selecione uma imagem para o banner.'; return
        content=await files[0].read(UPLOAD_READ_LIMIT)
        match=next(((ext,mime) for signature,ext,mime in ((b'\x89PNG\r\n\x1a\n','png','image/png'),
            (b'\xff\xd8\xff','jpg','image/jpeg'),(b'GIF87a','gif','image/gif'),
            (b'GIF89a','gif','image/gif'),(b'RIFF','webp','image/webp')) if content.startswith(signature)),None)
        if match and match[0]=='webp' and content[8:12]!=b'WEBP': match=None
        if not match or not 0<len(content)<=5*1024*1024:
            self.notice='Envie uma imagem PNG, JPG, WEBP ou GIF válida de até 5 MB.'; return
        self._discard_profile_banner()
        self.profile_banner_remove_requested=False
        extension,mime=match
        name=Path(str(getattr(files[0],'name','') or getattr(files[0],'filename','') or '')).name
        self._profile_banner_content=content
        self.profile_banner_filename=name or f'banner.{extension}'
        self.profile_banner_mime=mime
        self.notice=''
        return rx.clear_selected_files('profile_banner_upload')

    def _discard_profile_banner(self):
        self._profile_banner_content=b''; self.profile_banner_filename=''; self.profile_banner_mime=''
        self._profile_banner_uploaded_url=''

    @rx.event
    def remove_staged_profile_banner(self):
        self._discard_profile_banner()
        self.notice='Seleção de banner removida.'

    @rx.event
    def request_profile_banner_removal(self):
        if not self.owns_profile:
            self.notice='Somente o dono do perfil pode trocar o banner.'
            return
        self.profile_banner_remove_requested=not self.profile_banner_remove_requested
        self.notice='O banner atual será removido ao salvar.' if self.profile_banner_remove_requested else 'Remoção do banner cancelada.'

    @rx.event
    async def follow(self, uid: str):
        try:
            if isinstance(uid,bool) or not str(uid).strip().isdigit() or int(uid)<=0:
                raise ValueError
            uid=str(int(uid))
        except (ValueError,TypeError):
            self.notice='Escolha um perfil válido.'; return
        if uid in self.following_pending: return
        if uid==str(self.user_id): self.notice='Este é o seu perfil.'; return
        if uid in self.blocked_ids and uid not in self.following_ids:
            self.notice='Você bloqueou este membro. Desbloqueie para voltar a segui-lo.'; return
        stamp=self._route_stamp(); owner=self.user_id
        self.following_pending=[*self.following_pending,uid]
        yield
        def current():
            return stamp==self._route_stamp() and owner==self.user_id
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not current(): return
            self._follow_generation+=1
            method='DELETE' if uid in self.following_ids else 'PUT'
            result=await self._call(method,f'/follows/{uid}')
            if not current(): return
            if (isinstance(result,dict) and str(result.get('follower_id'))==str(owner)
                    and str(result.get('followed_id'))==uid
                    and (type(result.get('following')) is bool or ('following' not in result and method=='PUT'))):
                following=result.get('following',True)
            elif method=='DELETE' and isinstance(result,dict) and result.get('success') is True and 'following' not in result:
                # Legacy DELETE returns only success; verify persisted direction.
                confirmed=await self._call('GET',f'/profiles/{owner}')
                if not current(): return
                if not isinstance(confirmed,dict) or not isinstance(confirmed.get('following'),list):
                    raise APIError('Não foi possível confirmar a conexão. Atualize o perfil.')
                following=any(str(row.get('followed_id'))==uid for row in rows(confirmed['following']))
            else:
                raise APIError('Não foi possível confirmar a conexão. Atualize o perfil.')
            ids=[item for item in self.following_ids if item!=uid]
            self.following_ids=[*ids,uid] if following else ids
            self.notice='Conexões atualizadas.'
        except APIError as exc:
            if current(): self._failure(exc)
        finally:
            self._follow_generation+=1
            self.following_pending=[item for item in self.following_pending if item!=uid]

    # ----- bloqueio e menu da foto de perfil --------------------------------
    @staticmethod
    def _member_id(uid) -> str:
        if isinstance(uid,bool): return ''
        text=str(uid if uid is not None else '').strip()
        return str(int(text)) if text.isdigit() and int(text)>0 else ''

    @rx.event
    async def load_relations(self, include_following: bool = False):
        """Carrega quem a sessão bloqueou (e, se pedido, quem ela segue) para o menu da foto."""
        await self._validate_navigation_session()
        owner=self.user_id; token=self._token()
        if owner<=0 or not token:
            self.blocked_ids=[]; return
        block_generation=self._block_generation; follow_generation=self._follow_generation
        def current():
            return owner==self.user_id and token==self._token()
        try:
            data=await self._call('GET','/blocks',paginate=False)
        except APIError as exc:
            if not current(): return
            if exc.status==401: self._failure(exc); return
            # Rota ainda não publicada (404) ou falha transitória: mantém o estado
            # atual; o Xano continua recusando ações proibidas pelo bloqueio.
            data=None
        if (current() and block_generation==self._block_generation and isinstance(data,dict)
                and isinstance(data.get('blocked_ids'),list)):
            ids=[self._member_id(i) for i in data['blocked_ids']]
            self.blocked_ids=list(dict.fromkeys(i for i in ids if i))
        if not include_following or not current(): return
        try:
            profile=await self._call('GET',f'/profiles/{owner}')
        except APIError as exc:
            if current() and exc.status==401: self._failure(exc)
            return
        if (current() and follow_generation==self._follow_generation and isinstance(profile,dict)
                and isinstance(profile.get('following'),list)):
            self.following_ids=[str(f['followed_id']) for f in rows(profile['following'])
                                if isinstance(f,dict) and self._member_id(f.get('followed_id'))]

    @rx.event
    def open_profile_menu(self, key: str):
        self.profile_menu_key=str(key or '')[:120]

    @rx.event
    def set_profile_menu(self, key: str, opened: bool):
        key=str(key or '')[:120]
        if opened is True: self.profile_menu_key=key
        elif self.profile_menu_key==key: self.profile_menu_key=''

    @rx.event
    def close_profile_menu(self):
        self.profile_menu_key=''

    def _close_block_confirm(self):
        self.block_confirm_user=''; self.block_confirm_name=''; self.block_confirm_action=''; self.block_error=''

    @rx.event
    def ask_block(self, uid: str, name: str = ''):
        """Abre a confirmação de bloquear ou desbloquear, conforme o estado atual."""
        uid=self._member_id(uid)
        self.profile_menu_key=''
        if not uid:
            self.notice='Escolha um perfil válido.'; return
        if self.user_id<=0 or not self._token():
            return rx.redirect('/login')
        if uid==str(self.user_id):
            self.notice='Você não pode bloquear a si mesmo.'; return
        if uid in self.block_pending: return
        self.block_confirm_user=uid
        self.block_confirm_name=str(name or '').strip()[:80] or 'este membro'
        self.block_confirm_action='unblock' if uid in self.blocked_ids else 'block'
        self.block_error=''

    @rx.event
    def set_block_confirm_open(self, opened: bool):
        if not opened and self.block_confirm_user not in self.block_pending:
            self._close_block_confirm()

    @rx.event
    async def confirm_block(self):
        uid=self._member_id(self.block_confirm_user); action=self.block_confirm_action
        if not uid or action not in ('block','unblock') or uid==str(self.user_id):
            self._close_block_confirm(); return
        if uid in self.block_pending: return
        owner=self.user_id
        self.block_pending=[*self.block_pending,uid]; self.block_error=''
        yield
        def current():
            return owner==self.user_id and owner>0
        try:
            if not await self._require_user():
                self._close_block_confirm()
                yield rx.redirect('/login'); return
            if not current(): return
            self._block_generation+=1; self._follow_generation+=1
            method='PUT' if action=='block' else 'DELETE'
            result=await self._call(method,f'/blocks/{uid}')
            if not current(): return
            expected=action=='block'
            if not (isinstance(result,dict) and str(result.get('blocked_id'))==uid
                    and type(result.get('blocked')) is bool and result['blocked'] is expected):
                raise APIError('Não foi possível confirmar o bloqueio. Atualize a página.')
            ids=[i for i in self.blocked_ids if i!=uid]
            if expected:
                self.blocked_ids=[*ids,uid]
                # O Xano desfez o seguir nos dois sentidos na mesma transação.
                self.following_ids=[i for i in self.following_ids if i!=uid]
                self.notice='Membro bloqueado. Vocês deixaram de se seguir e não podem trocar mensagens.'
            else:
                self.blocked_ids=ids
                self.notice='Membro desbloqueado. O seguir anterior não é restaurado automaticamente.'
            self._close_block_confirm()
            path=self.router.url.path.rstrip('/')
            if path=='/mensagens' or path.startswith('/mensagens/'):
                yield MessagesState.load_inbox
                if path!='/mensagens': yield MessagesState.refresh_conversation
            elif path==f'/perfil/{uid}':
                yield SocialState.visit('profile')
        except APIError as exc:
            if not current(): return
            if exc.status==401:
                self._close_block_confirm(); self._failure(exc)
                yield rx.redirect('/login'); return
            self.block_error={403:'Operação não permitida.',404:'Membro não encontrado.',
                              400:'Você não pode bloquear a si mesmo.'}.get(exc.status,str(exc) or 'Não foi possível atualizar o bloqueio.')
        finally:
            self._block_generation+=1; self._follow_generation+=1
            self.block_pending=[i for i in self.block_pending if i!=uid]

    async def _refresh_posts(self):
        stamp=self._route_stamp()
        generation=self._feed_generation; owner=self.user_id
        def current():
            return stamp==self._route_stamp() and generation==self._feed_generation and owner==self.user_id
        feed_response=await self._call('GET','/feed',params={'per_page':20})
        if (isinstance(feed_response,dict) and set(feed_response)=={'public_rows'}
                and isinstance(feed_response['public_rows'],list)):
            feed_response=feed_response['public_rows']
        data=rows(feed_response)
        if not current(): return
        warnings=[]
        try:
            own=rows(await self._call('GET','/posts',params={'user_id':self.user_id,'per_page':20}))
        except APIError as exc:
            if exc.status in (401,403): raise
            own=[]; warnings.append('Não foi possível carregar suas publicações: '+str(exc))
        if not current(): return
        combined={str(p['id']):p for p in data+own}
        try:
            liked=[str(i['post_id']) for i in rows(await self._call('GET','/likes'))]
        except APIError as exc:
            if exc.status in (401,403): raise
            if exc.status!=404: warnings.append('Não foi possível atualizar curtidas: '+str(exc))
            # Older workspaces have no /likes route. Resolve like state only
            # when a user opens a discussion or taps its like button.
            liked=[pid for pid in self.liked_posts if pid in combined]
        if not current(): return
        self.feed_error=''
        self.feed_warning=' '.join(warnings)
        self.liked_posts=liked; self.posts=[]
        def post_timestamp(post):
            value=post.get('created_at') or 0
            try:
                return float(value.timestamp()) if hasattr(value,'timestamp') else float(value)
            except (TypeError,ValueError):
                return 0.0
        for p in sorted(combined.values(),key=post_timestamp,reverse=True):
            person=self._person(p['user_id']); m=self._media.get(str(p.get('media_id')), {})
            timestamp=post_timestamp(p)
            # Xano timestamps are milliseconds; accept seconds from legacy fixtures/workspaces too.
            published=datetime.fromtimestamp(timestamp / (1000 if timestamp > 10_000_000_000 else 1),tz=timezone.utc)
            image=(p.get('image_url') if p.get('image_provider')=='cloudinary'
                   else p.get('image') or p.get('image_url') or p.get('image_file')) or ''
            if isinstance(image,dict):
                image=image.get('url') or image.get('path') or image.get('file') or ''
                if isinstance(image,dict):
                    image=image.get('url') or image.get('path') or ''
            if isinstance(image,str) and (image.startswith('/') or image.startswith('vault/')):
                endpoint=urlsplit(base_url('social'))
                image=f'{endpoint.scheme}://{endpoint.netloc}/'+image.lstrip('/')
            self.posts.append(dict(id=str(p['id']),user_id=str(p['user_id']),author=person['display_name'],
                avatar=person['avatar_url'],media_cover=catalog.safe_url(m.get('cover_url')),
                body=str(p.get('body') or ''),published_at=published.strftime('%d/%m/%Y'),spoiler=str(bool(p.get('spoiler'))),media_id=str(p.get('media_id') or 0),media_title=m.get('title',''),
                image_url=catalog.safe_url(image),image_provider=str(p.get('image_provider') or ''),
                image_revision=str(p.get('image_revision') or 0),
                likes_count=str(p.get('likes_count','')),comments_count=str(p.get('comments_count',''))))

    @rx.event
    async def load_feed(self):
        stamp=self._route_stamp()
        self._feed_generation+=1; generation=self._feed_generation
        self.feed_loading=True; self.feed_error=''; self.feed_warning=''
        def current():
            return stamp==self._route_stamp() and generation==self._feed_generation
        self.close_discussion(); self.post_interaction_errors={}
        self.posts=[]; self.comments=[]; self.notice=''
        try:
            if not await self._require_user(navigation=True): return rx.redirect('/login')
            if not current(): return
            reference_warning=''
            try:
                await self._load_reference()
            except APIError as exc:
                if exc.status in (401,403): raise
                reference_warning='Alguns dados de autores ou obras não puderam ser carregados: '+str(exc)
            if current():
                await self._refresh_posts()
                if current(): self.feed_warning=' '.join(filter(None,[reference_warning,self.feed_warning]))
        except APIError as exc:
            if current(): self.feed_error=str(exc); self._failure(exc)
        finally:
            if current(): self.feed_loading=False

    @rx.event
    def edit_post(self, pid: str):
        if self.post_saving: return
        for p in self.posts:
            if p['id']==pid and p['user_id']==str(self.user_id):
                self.post_editor_token=uuid.uuid4().hex
                self.post_editor_open=True
                self.edit_post_id=pid; self.edit_post_body=p['body']; self.edit_post_media=p['media_id']; self.edit_post_spoiler=p['spoiler']=='True'
                self._post_media_raw=deepcopy(self._media.get(p['media_id'],
                    {'id':int(p['media_id']),'title':p.get('media_title','')})) if p['media_id']!='0' else {}
                if self._post_media_raw:
                    item=present_media(self._post_media_raw)
                    self.post_media_selected={k:item[k] for k in ('id','key','title','cover')}
                else:
                    self.post_media_selected={'id':'','key':'','title':'','cover':''}
                self.post_existing_image_url=p.get('image_url','')
                self.post_existing_image_provider=str(p.get('image_provider') or '')
                self.post_existing_image_revision=int(p.get('image_revision') or 0)
                self.post_image_remove_requested=False

    @rx.event
    def cancel_post(self):
        self.post_editor_open=False
        self.edit_post_id=''; self.edit_post_body=''; self.edit_post_media='0'; self.edit_post_spoiler=False
        self.post_editor_token=''
        self.post_media_query=''; self.post_media_results=[]; self.post_media_searching=False
        self._post_media_candidates={}; self._post_media_raw={}
        self.post_media_selected={'id':'','key':'','title':'','cover':''}
        self.post_existing_image_url=''
        self.post_existing_image_provider=''; self.post_existing_image_revision=0
        self.post_image_remove_requested=False
        self._discard_post_upload()

    @rx.event
    async def save_post(self, form: dict):
        if self.post_image_staging:
            self.notice='Aguarde o carregamento da imagem antes de publicar.'
            return
        if self.post_saving: return
        post_id=str(form.get('post_id',self.edit_post_id)).strip()
        editor_token=str(form.get('editor_token',self.post_editor_token))
        if post_id!=self.edit_post_id or editor_token!=self.post_editor_token:
            self.notice='A publicação mudou. Abra a edição novamente.'
            return
        owner=self.user_id; token=self._token()
        def current():
            return (self.user_id==owner and self._token()==token and
                    self.edit_post_id==post_id and self.post_editor_token==editor_token)
        self.post_saving=True
        yield
        try:
            if not await self._require_user():
                yield rx.redirect('/login')
                return
            if not current():
                self.notice='A sessão ou a publicação mudou. Abra o editor novamente.'
                return
            media_id=await self._persist_post_media()
            if not current():
                self.notice='A sessão ou a publicação mudou. Abra o editor novamente.'
                return
            method='PUT' if post_id else 'POST'
            path='/posts'+('/'+post_id if post_id else '')
            payload=dict(body=str(form.get('body','')).strip(),media_id=media_id,spoiler=form.get('spoiler')=='on')
            if not payload['body'] or len(payload['body'])>5000:
                raise APIError('O texto deve ter entre 1 e 5000 caracteres.')
            external_enabled=os.getenv('CLOUDINARY_UPLOADS_ENABLED','false').strip().lower()=='true'
            if self._post_image_path and external_enabled:
                image_path=Path(self._post_image_path)
                content=image_path.read_bytes()
                operation_key=hashlib.sha256((str(owner)+'/'+post_id+'/'+editor_token+'/'+
                    hashlib.sha256(content).hexdigest()).encode()).hexdigest()[:32]
                self._invalidate_navigation_reads()
                try:
                    reservation,image=await prepare_image(token=token,owner_id=owner,
                        operation_key=operation_key,post_id=int(post_id or 0),
                        expected_revision=self.post_existing_image_revision,content=content,
                        mime=self.post_image_mime,current=current)
                    if not current(): return
                    if image is not None:
                        payload.update(image_reservation_id=reservation.id,image_version=image.version)
                        if post_id:
                            payload.update(image_action='replace',
                                expected_image_revision=self.post_existing_image_revision)
                        await self._call(method,path,payload)
                finally:
                    self._invalidate_navigation_reads()
            elif self._post_image_path:
                if self.post_existing_image_provider=='cloudinary':
                    raise APIError('Novos uploads externos estão desativados. A imagem atual foi preservada.')
                image_path=Path(self._post_image_path)
                form_data={key:str(value).lower() if isinstance(value,bool) else str(value)
                           for key,value in payload.items()}
                # Multipart bypasses _call; invalidate on both sides just like
                # JSON writes, including an uncertain outcome after a timeout.
                self._invalidate_navigation_reads()
                try:
                    await upload_file(path,method=method,token=token,data=form_data,field='image_upload',
                        filename=image_path.name,content=image_path.read_bytes(),mime=self.post_image_mime)
                finally:
                    self._invalidate_navigation_reads()
            elif self.post_image_remove_requested:
                capabilities=await self._call('GET','/post-image-capabilities',paginate=False)
                if not current(): return
                if not isinstance(capabilities,dict) or capabilities.get('contract_version')!=1:
                    raise APIError('A remoção de imagem ainda não está disponível.')
                payload.update(image_action='remove',
                    expected_image_revision=self.post_existing_image_revision)
                await self._call(method,path,payload)
            else:
                await self._call(method,path,payload)
            if not current(): return
            self.cancel_post(); await self._refresh_posts(); self.notice='Publicação salva.'
        except (ValueError,TypeError): self.notice='Selecione uma obra válida.'
        except APIError as exc:
            if current(): self._failure(exc)
        finally: self.post_saving=False

    @rx.event
    async def remove_post(self, pid: str):
        if not await self._require_user(): return rx.redirect('/login')
        try:
            await self._call('DELETE',f'/posts/{int(pid)}'); self.comments=[]; self.selected_post=''
            await self._refresh_posts(); self.notice='Publicação removida.'
        except APIError as exc: self._failure(exc)

    @rx.event
    def open_report(self, target_type: str, target_id: str):
        if not self.is_authenticated:
            return rx.redirect('/login')
        target_id = str(target_id).strip()
        external_media = target_type == 'media' and bool(self._selected_raw)
        if target_type not in ('post', 'comment', 'profile', 'media', 'review') or (not target_id and not external_media):
            self.notice = 'Este conteúdo não pode ser denunciado.'
            return
        self.report_target_type = target_type
        self.report_target_id = target_id or '0'
        self.report_reason = 'spam'
        self.report_description = ''
        self.report_error = ''
        self.report_dialog_open = True

    @rx.event
    def close_report(self):
        if not self.report_sending:
            self.report_dialog_open = False
            self.report_target_type = ''
            self.report_target_id = ''
            self.report_description = ''
            self.report_error = ''

    @rx.event
    def set_report_reason(self, value: str):
        if value in ('spam', 'harassment', 'inappropriate', 'other'):
            self.report_reason = value

    @rx.event
    def set_report_description(self, value: str):
        self.report_description = value[:2000]

    @rx.event
    async def submit_report(self, form: dict):
        if self.report_sending or not self.report_target_type or not self.report_target_id:
            return
        remaining = math.ceil(self._report_retry_at - time.monotonic())
        if remaining > 0:
            self.report_error = f'Aguarde {remaining} segundos antes de tentar enviar novamente.'
            return
        reason = str(form.get('reason', self.report_reason))
        description = str(form.get('description', self.report_description) or '').strip()[:2000]
        self.report_description = description
        if not description:
            self.report_error = 'Escreva os detalhes da denúncia antes de enviar.'
            return
        if reason not in ('spam', 'harassment', 'inappropriate', 'other'):
            self.report_error = 'Selecione um motivo válido.'
            return
        self.report_reason = reason
        self.report_sending = True
        self.report_error = ''
        self.notice = ''
        yield
        try:
            # The protected POST validates the session in Xano. Avoid an extra
            # auth/me request for an already identified member at every submission.
            if not self.is_authenticated:
                yield rx.redirect('/login')
                return
            if self.report_target_type == 'media' and self.report_target_id in ('0', ''):
                self.report_target_id = str(await self._persist_selected())
            await self._call('POST', '/reports', data={
                'target_type': self.report_target_type,
                'target_id': self.report_target_id,
                'reason': reason,
                'description': description,
            }, paginate=False)
            self.report_sending = False
            self.close_report()
            self.notice = 'Report enviado para análise. O conteúdo não foi alterado.'
        except APIError as exc:
            if exc.status == 429:
                wait = max(1, exc.retry_after or 30)
                self._report_retry_at = time.monotonic() + wait
                self.report_error = f'Muitas solicitações. Aguarde {wait} segundos para reenviar. Seus dados foram mantidos.'
            else:
                self.report_error = str(exc)
            self._failure(exc)
        finally:
            self.report_sending = False

    @rx.event
    async def discussion(self, pid: str):
        if not pid.isdecimal(): return
        if self.selected_post!=pid:
            self.edit_comment_id=''; self.edit_comment_body=''
            self.comment_editor_token=uuid.uuid4().hex
        self.selected_post=pid
        self._discussion_generation+=1
        generation=self._discussion_generation
        stamp=self._route_stamp()
        self.comments=[]; self.discussion_error=''; self.discussion_loading=True
        yield
        try:
            await self._fetch_discussion(pid,generation,stamp)
        except APIError as exc:
            if self._discussion_current(pid,generation,stamp):
                self.discussion_error=str(exc)
                if exc.status in (401,403): self._failure(exc)
        finally:
            if self._discussion_current(pid,generation,stamp): self.discussion_loading=False

    def _discussion_current(self,pid,generation,stamp):
        return self.selected_post==pid and generation==self._discussion_generation and stamp==self._route_stamp()

    async def _fetch_discussion(self,pid,generation,stamp):
        data=await self._call('GET',f'/posts/{int(pid)}/discussion')
        if not self._discussion_current(pid,generation,stamp): return
        self._validate_discussion(data)
        self.comments=[dict(id=str(c['id']),user_id=str(c['user_id']),body=str(c['body']),
            author=self._person(c['user_id'])['display_name'],avatar=self._person(c['user_id'])['avatar_url']) for c in data['comments']]
        self._set_post_counts(pid,len(data['likes']),len(data['comments']))
        if any(str(l.get('user_id'))==str(self.user_id) for l in data['likes']):
            if pid not in self.liked_posts: self.liked_posts.append(pid)
        elif pid in self.liked_posts: self.liked_posts.remove(pid)

    def _validate_discussion(self,data):
        if (not isinstance(data,dict) or not isinstance(data.get('comments'),list)
                or not isinstance(data.get('likes'),list)
                or any(not isinstance(c,dict) or not all(key in c for key in ('id','user_id','body')) for c in data.get('comments',[]))
                or any(not isinstance(l,dict) or 'user_id' not in l for l in data.get('likes',[]))):
            raise APIError('Não foi possível carregar as interações. Tente novamente.')

    def _set_post_counts(self, pid: str, likes: int, comments: int):
        self.posts=[dict(post, likes_count=str(likes), comments_count=str(comments))
                    if post['id']==pid else post for post in self.posts]

    @rx.event
    def close_discussion(self):
        self._discussion_generation+=1
        self.selected_post=''
        self.comments=[]
        self.edit_comment_id=''
        self.edit_comment_body=''
        self.comment_editor_token=''
        self.discussion_loading=False; self.discussion_error=''

    @rx.event
    def set_discussion_open(self,opened: bool):
        if not opened: self.close_discussion()

    @rx.event
    def set_comment_body(self,body: str):
        if not self.comment_saving: self.edit_comment_body=body[:2000]

    @rx.event
    def cancel_comment_edit(self):
        if self.comment_saving: return
        self.edit_comment_id=''; self.edit_comment_body=''
        self.comment_editor_token=uuid.uuid4().hex

    @rx.event
    async def like(self, pid: str):
        if not pid.isdecimal() or pid in self.liking_posts: return
        self.liking_posts.append(pid)
        self.post_interaction_errors.pop(pid,None)
        stamp=self._route_stamp()
        yield
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if stamp!=self._route_stamp(): return
            data=await self._call('GET',f'/posts/{int(pid)}/discussion')
            if stamp!=self._route_stamp(): return
            self._validate_discussion(data)
            already_liked=any(str(like.get('user_id'))==str(self.user_id) for like in data['likes'])
            await self._call('DELETE' if already_liked else 'PUT',f'/posts/{int(pid)}/like')
            if stamp!=self._route_stamp(): return
            if already_liked:
                if pid in self.liked_posts: self.liked_posts.remove(pid)
            elif pid not in self.liked_posts:
                self.liked_posts.append(pid)
            count=len(data['likes'])-int(already_liked)+int(not already_liked)
            self._set_post_counts(pid, count, len(data['comments']))
        except APIError as exc:
            if stamp==self._route_stamp():
                self.post_interaction_errors[pid]=str(exc)
                if exc.status in (401,403): self._failure(exc)
        finally:
            if pid in self.liking_posts: self.liking_posts.remove(pid)

    @rx.event
    def edit_comment(self, cid: str):
        if self.comment_saving: return
        for c in self.comments:
            if c['id']==cid and c['user_id']==str(self.user_id):
                self.edit_comment_id=cid; self.edit_comment_body=c['body']; self.comment_editor_token=uuid.uuid4().hex

    @rx.event
    async def save_comment(self, form: dict):
        if self.comment_saving or self.deleting_comments or self.discussion_loading or not self.selected_post: return
        pid=self.selected_post; cid=self.edit_comment_id; generation=self._discussion_generation; stamp=self._route_stamp()
        token=self.comment_editor_token
        if not token or str(form.get('post_id',''))!=pid or str(form.get('comment_token',''))!=token: return
        body=str(form.get('body','')).strip()
        if not body or len(body)>2000:
            self.discussion_error='Escreva um comentário de até 2000 caracteres.'
            return
        self.edit_comment_body=body; self.discussion_error=''; self.comment_saving=True
        yield
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not self._discussion_current(pid,generation,stamp): return
            await self._call('PUT' if cid else 'POST','/comments'+('/'+cid if cid else ''),dict(post_id=int(pid),body=body))
            if not self._discussion_current(pid,generation,stamp): return
            self.edit_comment_id=''; self.edit_comment_body=''; self.comment_editor_token=uuid.uuid4().hex
            try:
                await self._fetch_discussion(pid,generation,stamp)
            except APIError:
                if self._discussion_current(pid,generation,stamp):
                    self.discussion_error='Comentário salvo. Não foi possível atualizar a lista; tente recarregar os comentários.'
        except APIError as exc:
            if self._discussion_current(pid,generation,stamp):
                self.discussion_error=str(exc)
                if exc.status in (401,403): self._failure(exc)
        finally: self.comment_saving=False

    @rx.event
    async def remove_comment(self, cid: str):
        if self.comment_saving or self.deleting_comments or not any(c['id']==cid and c['user_id']==str(self.user_id) for c in self.comments): return
        pid=self.selected_post; generation=self._discussion_generation; stamp=self._route_stamp()
        self.deleting_comments.append(cid); self.discussion_error=''
        yield
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not self._discussion_current(pid,generation,stamp): return
            await self._call('DELETE',f'/comments/{int(cid)}')
            if self._discussion_current(pid,generation,stamp):
                self.comments=[c for c in self.comments if c['id']!=cid]
                if self.edit_comment_id==cid: self.cancel_comment_edit()
                await self._fetch_discussion(pid,generation,stamp)
        except APIError as exc:
            if self._discussion_current(pid,generation,stamp): self.discussion_error=str(exc)
        finally:
            if cid in self.deleting_comments: self.deleting_comments.remove(cid)

    @rx.event
    async def load_lists(self, refresh_media: bool = True):
        stamp=self._route_stamp()
        self.notice=''
        if refresh_media:
            self.list_scope='own'
            self.lists=[]; self.list_items=[]
            self.selected_list={'id':'','title':'','description':'','user_id':'','is_public':'True'}
        await self._validate_navigation_session()
        if stamp!=self._route_stamp(): return
        try:
            if refresh_media: await self._load_media()
            if stamp!=self._route_stamp(): return
            scope=self.list_scope if self.user_id else 'public'
            owner=self.user_id
            if self.user_id and scope=='own': await self._ensure_default_lists()
            if stamp!=self._route_stamp(): return
            result=rows(await self._call('GET','/lists' if scope=='own' else '/lists/public'))
            if (stamp!=self._route_stamp() or owner!=self.user_id
                    or scope!=(self.list_scope if self.user_id else 'public')): return
            eligible=[i for i in result if str(i.get('user_id'))==str(owner)] if scope=='own' else [
                i for i in result if i.get('is_public') is True]
            authors={}
            if scope=='public':
                try:
                    profiles=rows(await self._call('GET','/profiles'))
                    authors={str(p['user_id']):dict(
                        display_name=str(p.get('display_name') or p.get('username') or 'Usuário'),
                        avatar_url=catalog.safe_url(p.get('avatar_url'))) for p in profiles}
                except APIError:
                    # Public lists remain usable when profile references fail.
                    pass
            if (stamp!=self._route_stamp() or owner!=self.user_id
                    or scope!=(self.list_scope if self.user_id else 'public')): return
            self.public_list_authors=authors
            combined={str(i['id']):i for i in eligible}
            self.lists=[{k:str(v if v is not None else '') for k,v in i.items()} for i in combined.values()]
        except APIError as exc:
            if stamp==self._route_stamp(): self._failure(exc)

    @rx.event
    async def change_list_scope(self, scope: str):
        if scope not in ('own','public') or self.list_saving: return
        self.list_scope=scope
        self._visit_generation+=1
        self.visible_count=20
        self.lists=[]; self.list_items=[]
        self.public_list_authors={}
        self.selected_list={'id':'','title':'','description':'','user_id':'','is_public':'True'}
        self.list_editor_open=False
        self._reset_list_search()
        await self.load_lists(refresh_media=False)

    @rx.event
    def new_list(self):
        self._reset_list_search()
        self.list_editor_open=True
        self.selected_list=dict(id='',title='',description='',user_id=str(self.user_id),is_public='True'); self.list_items=[]

    @rx.event
    async def open_list(self, lid: str):
        self._reset_list_search()
        stamp=self._route_stamp()
        self.list_items=[]; item=next((i for i in self.lists if i['id']==lid),None)
        if not item: return
        self.selected_list=item
        try:
            path=f'/lists/{int(lid)}/items' if self.owns_list else f'/lists/public/{int(lid)}/items'
            items=rows(await self._call('GET',path))
            if stamp!=self._route_stamp() or self.selected_list.get('id')!=lid: return
            self.list_items=[present_media(self._media.get(str(i['media_id']),{'id':i['media_id']})) for i in items]
        except APIError as exc:
            if stamp==self._route_stamp() and self.selected_list.get('id')==lid: self._failure(exc)

    @rx.event
    async def save_list(self, form: dict):
        if self.list_saving: return
        if not str(form.get('title','')).strip(): self.notice='Informe um título para a lista.'; return
        stamp=self._route_stamp(); lid=self.selected_list.get('id','')
        generation=self._list_search_generation; owner=self.user_id
        def current():
            return (stamp==self._route_stamp() and owner==self.user_id
                    and generation==self._list_search_generation and self.selected_list.get('id','')==lid)
        self.list_saving=True
        yield
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not current(): return
            result=await self._call('PUT' if lid else 'POST','/lists'+('/'+lid if lid else ''),dict(
                title=str(form.get('title','')).strip(),description=str(form.get('description','')).strip(),is_public=form.get('is_public')=='on'))
            if not current(): return
            if (not isinstance(result,dict) or not str(result.get('id','')).isdigit()
                    or int(result['id'])<=0 or (lid and str(result['id'])!=lid)):
                raise APIError('Não foi possível confirmar a lista salva. Atualize suas listas.')
            await self.load_lists(refresh_media=False)
            if not current() or self.notice: return
            await self.open_list(str(result['id']))
            if (stamp!=self._route_stamp() or owner!=self.user_id
                    or self.selected_list.get('id')!=str(result['id']) or self.notice): return
            self.notice='Lista salva.'; self.list_editor_open=False
        except APIError as exc:
            if current(): self._failure(exc)
        finally:
            self.list_saving=False

    @rx.event
    async def remove_list(self):
        if self.list_saving: return
        stamp=self._route_stamp(); lid=self.selected_list.get('id','')
        generation=self._list_search_generation; owner=self.user_id
        def current():
            return (stamp==self._route_stamp() and owner==self.user_id
                    and generation==self._list_search_generation and self.selected_list.get('id','')==lid)
        self.list_saving=True
        yield
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not current(): return
            await self._call('DELETE','/lists/'+str(int(lid)))
            if not current(): return
            await self.load_lists(refresh_media=False)
            if not current() or self.notice: return
            self.new_list(); self.notice='Lista removida.'; self.list_editor_open=False
        except (ValueError,KeyError):
            if current(): self.notice='Escolha uma lista.'
        except APIError as exc:
            if current(): self._failure(exc)
        finally:
            self.list_saving=False

    @rx.event
    async def add_list_item(self, form: dict):
        if not await self._require_user(): return rx.redirect('/login')
        if not self.owns_list:
            self.notice='Escolha uma lista sua.'
            return
        try:
            lid=str(int(self.selected_list['id']))
            await self._call('POST',f'/lists/{lid}/items',{'media_id':int(form.get('media_id') or 0)})
            await self.open_list(lid); self.notice='Obra adicionada.'
        except (ValueError,KeyError): self.notice='Salve a lista e escolha uma obra.'
        except APIError as exc: self._failure(exc)

    def _reset_list_search(self):
        self._list_search_generation+=1
        self.list_media_query=''; self.list_media_results=[]; self._list_media_candidates={}
        self.list_media_searching=False; self.list_media_error=''

    @rx.event
    def update_list_media_query(self, value: str):
        self._list_search_generation+=1
        self.list_media_query=value[:160]
        self.list_media_results=[]; self._list_media_candidates={}; self.list_media_error=''
        self.list_media_searching=False

    @rx.event
    async def search_list_media(self):
        if not self.owns_list: return
        query=self.list_media_query.strip()
        if not query:
            self.list_media_error='Digite o nome de uma obra para pesquisar.'
            return
        self._list_search_generation+=1
        generation=self._list_search_generation
        context=(self._route_stamp(),self.selected_list.get('id'),self.user_id)
        self.list_media_searching=True; self.list_media_error=''; self.list_media_results=[]
        self._list_media_candidates={}
        yield
        def current():
            return generation==self._list_search_generation and context==(self._route_stamp(),self.selected_list.get('id'),self.user_id)
        try:
            found,errors=await catalog.search(query,'all')
            if not current(): return
            candidates={str(m.get('identity_key') or 'local:'+str(m['id'])):deepcopy(m)
                        for m in found+list(self._media.values())
                        if (m.get('identity_key') or m.get('id')) and catalog.title_score(query,m)>0}
            ranked=catalog.relevant_results(query,list(candidates.values()))[:24]
            self._list_media_candidates={str(m.get('identity_key') or 'local:'+str(m['id'])):m for m in ranked}
            self.list_media_results=[]
            for key,item in self._list_media_candidates.items():
                shown=present_media(item); shown['key']=key
                self.list_media_results.append(shown)
            self.list_media_error=' '.join(errors) or ('Nenhuma obra encontrada.' if not ranked else '')
        except APIError as exc:
            if current(): self.list_media_error=str(exc)
        finally:
            if current(): self.list_media_searching=False

    async def _persist_list_candidate(self, item: dict) -> dict:
        item=deepcopy(item)
        if item.get('id'): return item
        payload={k:item[k] for k in ('external_source','external_id','media_type','title','description','cover_url','year','details') if k in item}
        result=await self._call('POST','/media',payload)
        if not isinstance(result,dict) or not result.get('id'):
            raise APIError('Não foi possível identificar a obra.')
        if item.get('identity_key') and result.get('identity_key')!=item['identity_key']:
            raise APIError('A identidade da obra não corresponde ao resultado.',409)
        return result

    @rx.event
    async def add_list_result(self, key: str):
        if self.list_item_saving or not self.owns_list: return
        item=deepcopy(self._list_media_candidates.get(key) or {})
        if not item: return
        lid=self.selected_list.get('id'); owner=self.user_id; token=self._token()
        generation=self._list_search_generation
        self.list_item_saving=True
        yield
        def current():
            return owner==self.user_id and token==self._token() and lid==self.selected_list.get('id') and generation==self._list_search_generation and self.owns_list
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not current(): return
            record=await self._persist_list_candidate(item)
            if not current(): return
            mid=str(record['id'])
            if any(row['id']==mid for row in self.list_items):
                self.notice='Esta obra já está na lista.'; return
            await self._call('POST',f'/lists/{int(lid)}/items',{'media_id':int(mid)})
            if not current(): return
            self._media[mid]=record
            self._list_media_candidates[key]=record
            self.list_items=[*self.list_items,present_media(record)]
            self.notice='Obra adicionada à lista.'
        except (ValueError,KeyError):
            if current(): self.list_media_error='Selecione uma obra e uma lista válidas.'
        except APIError as exc:
            if current(): self.list_media_error=str(exc); self._failure(exc)
        finally:
            self.list_item_saving=False

    @rx.event
    def close_media_lists(self):
        if not self.list_item_saving:
            self.media_list_open=False; self.media_list_options=[]; self.media_list_target=''; self.media_list_error=''

    @rx.event
    def select_media_list(self, value: str):
        if not self.list_item_saving and any(row['id']==value for row in self.media_list_options):
            self.media_list_target=value

    @rx.event
    async def open_media_lists(self):
        if self.list_status_saving: return
        stamp=self._media_stamp()
        if not await self._require_user():
            yield rx.redirect('/login'); return
        if stamp!=self._media_stamp(): return
        self.media_list_open=True; self.media_list_loading=True
        self.media_list_options=[]; self.media_list_target=''; self.media_list_error=''
        yield
        try:
            found=rows(await self._call('GET','/lists'))
            if stamp!=self._media_stamp() or not self.media_list_open: return
            self.media_list_options=[{'id':str(row['id']),'title':str(row['title']),
                                      'default_key':str(row.get('default_key') or ''),
                                      'is_public':str(bool(row.get('is_public')))}
                                     for row in found if str(row.get('user_id'))==str(self.user_id)]
            if not self.media_list_options: self.media_list_error='Você ainda não tem listas. Crie uma em Minhas listas.'
        except APIError as exc:
            if stamp==self._media_stamp(): self.media_list_error=str(exc)
        finally:
            if stamp==self._media_stamp(): self.media_list_loading=False

    @rx.event
    async def add_current_media_to_list(self):
        if self.list_item_saving or self.list_status_saving: return
        lid=self.media_list_target
        if not any(row['id']==lid for row in self.media_list_options):
            self.media_list_error='Escolha uma lista sua.'; return
        stamp=self._media_stamp(); owner=self.user_id
        self.list_item_saving=True
        yield
        def current():
            return stamp==self._media_stamp() and owner==self.user_id and self.media_list_open and self.media_list_target==lid
        try:
            if not await self._require_user():
                yield rx.redirect('/login'); return
            if not current(): return
            mid=await self._persist_selected()
            if not current(): return
            await self._call('POST',f'/lists/{int(lid)}/items',{'media_id':mid})
            if not current(): return
            target=next(row for row in self.media_list_options if row['id']==lid)
            if target.get('default_key') in (f'{owner}:planned',f'{owner}:completed'):
                await self._load_selected_list_status(mid)
                if not current(): return
                if self.list_status_error:
                    self.media_list_error='Inclusão enviada; não foi possível confirmar o estado. Atualize a ficha.'
                    return
            self.notice='Obra adicionada à lista.'
            self.media_list_open=False
        except (ValueError,KeyError):
            if current(): self.media_list_error='Escolha uma lista válida.'
        except APIError as exc:
            if current(): self.media_list_error=str(exc); self._failure(exc)
        finally:
            self.list_item_saving=False

    @rx.event
    async def remove_list_item(self, mid: str):
        if self.list_item_saving or self.list_saving: return
        if not self.owns_list:
            self.notice='Escolha uma lista sua.'
            return
        stamp=self._route_stamp(); lid=self.selected_list.get('id',''); owner=self.user_id
        generation=self._list_search_generation
        def current():
            return (stamp==self._route_stamp() and owner==self.user_id
                    and generation==self._list_search_generation and self.selected_list.get('id','')==lid)
        try:
            list_id,media_id=int(lid),int(mid)
            if list_id<=0 or media_id<=0: raise ValueError('Invalid item')
        except (ValueError,TypeError):
            self.notice='Escolha uma lista e uma obra válidas.'
            return
        self.list_item_saving=True
        try:
            yield
            if not await self._require_user():
                if current() or (not self._token() and self._route_stamp()[:3]==stamp[:3]):
                    yield rx.redirect('/login')
                return
            if not current(): return
            await self._call('DELETE',f'/lists/{list_id}/items/{media_id}')
            if not current(): return
            await self.open_list(lid)
        except APIError as exc:
            if current(): self._failure(exc)
        finally:
            self.list_item_saving=False
