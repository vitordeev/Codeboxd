import unittest
import asyncio
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.admin import AdminState


class AdminDashboardTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        path = AdminState.get_full_name().split(".")
        self.state = rx.State(_reflex_internal_init=True).get_substate(path)
        self.state.admin_identity_loaded = True
        self.state._admin_identity_token = "admin-token"

    async def collect(self):
        return [event async for event in self.state.load_dashboard()]

    async def test_guest_is_redirected_before_dashboard_request(self):
        with patch("Codeboxd_main.state.session.request", new=AsyncMock()) as auth_request, patch(
            "Codeboxd_main.state.admin.request", new=AsyncMock()
        ) as dashboard_request:
            events = await self.collect()

        auth_request.assert_not_awaited()
        dashboard_request.assert_not_awaited()
        self.assertTrue(events)
        payload = {str(key): str(value) for key, value in events[-1].args}
        self.assertEqual(payload["path"], '"/admin/login"')

    async def test_member_is_redirected_and_never_requests_admin_data(self):
        self.state.session_token = "member-token"
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 7, "role": "member", "username": "member"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as dashboard_request:
            events = await self.collect()

        dashboard_request.assert_not_awaited()
        self.assertTrue(events)
        payload = {str(key): str(value) for key, value in events[-1].args}
        self.assertEqual(payload["path"], '"/"')

    async def test_admin_loads_real_metrics_and_recent_posts(self):
        self.state.session_token = "admin-token"
        payload = {
            "users_total": 12,
            "posts_total": 31,
            "media_total": 8,
            "reports_pending": 2,
            "pending_reports": [{"id": 3, "target_type": "post", "reason": "spam", "created_at": "2026-09-26"}],
            "recent_posts": [{"id": 9, "user_id": 4, "created_at": "2026-09-26 12:00:00"}],
        }
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin", "username": "admin"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value=payload)) as request:
            await self.collect()

        request.assert_awaited_once_with("GET", "/admin/dashboard", group="social", token="admin-token")
        self.assertEqual(self.state.dashboard_stats, {
            "users_total": "12", "posts_total": "31", "media_total": "8", "reports_pending": "2"
        })
        self.assertEqual(self.state.recent_posts[0]["id"], "9")
        self.assertEqual(self.state.pending_reports[0]["id"], "3")
        self.assertTrue(self.state.dashboard_updated_at)
        self.assertEqual(self.state.dashboard_error, "")

    async def test_dashboard_loads_admin_photo_on_initial_page_load(self):
        self.state.session_token = "admin-token"
        identity = {"profile": {"user_id": 1, "username": "admin", "display_name": "Admin",
                    "avatar_url": "http://images.example/admin.png"}, "interactions": [],
                    "followers": [], "following": []}
        dashboard = {"users_total": 1, "posts_total": 0, "media_total": 0,
                     "reports_pending": 0, "recent_posts": [], "pending_reports": []}
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin", "username": "admin"})), \
             patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                 side_effect=[identity, dashboard])) as request:
            self.state.admin_identity_loaded = False
            await self.collect()

        self.assertEqual(request.await_args_list[0].args, ("GET", "/profiles/1"))
        self.assertEqual(self.state.admin_avatar_url, "http://images.example/admin.png")

    async def test_shared_admin_guard_loads_photo_on_other_admin_pages(self):
        self.state.session_token = "admin-token"
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin", "username": "admin"})), \
             patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value={
                 "profile": {"user_id": 1, "username": "admin", "display_name": "Admin",
                             "avatar_url": "https://images.example/admin.png"},
                 "interactions": [], "followers": [], "following": [],
             })) as request:
            self.state.admin_identity_loaded = False
            allowed = await self.state._require_admin("catalog")

        self.assertIs(allowed, True)
        request.assert_awaited_once_with("GET", "/profiles/1", group="social", token="admin-token")
        self.assertEqual(self.state.admin_avatar_url, "https://images.example/admin.png")

    async def test_unavailable_dashboard_keeps_placeholders_and_shows_error(self):
        self.state.session_token = "admin-token"
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin", "username": "admin"}),
        ), patch(
            "Codeboxd_main.state.admin.request", new=AsyncMock(side_effect=APIError("Service unavailable", 503))
        ):
            await self.collect()

        self.assertEqual(set(self.state.dashboard_stats.values()), {"—"})
        self.assertEqual(self.state.dashboard_error, "Service unavailable")
        self.assertFalse(self.state.dashboard_updated_at)

    async def test_read_sections_recover_after_failure_without_losing_session(self):
        self.state.session_token = "admin-token"
        empty_page = {"items": [], "total": 0, "page": 1, "next_page": 0}
        dashboard = dict(users_total=2, posts_total=3, media_total=4, reports_pending=0,
                         recent_posts=[], pending_reports=[])
        for section, response, event in (
            ("dashboard", dashboard, lambda: self.state.load_dashboard()),
            ("users", empty_page, lambda: self.state.search_users({"search": "viewer"})),
            ("catalog", empty_page, lambda: self.state.show_all_catalog()),
            ("reports", empty_page, lambda: self.state.load_reports()),
        ):
            with self.subTest(section=section), patch(
                "Codeboxd_main.state.session.request", new=AsyncMock(return_value={"id": 1, "role": "admin"})
            ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                side_effect=[APIError("Temporary failure", 503), response]
            )) as request:
                async for _ in event():
                    pass
                self.assertEqual(getattr(self.state, section + "_error"), "Temporary failure")
                self.assertFalse(getattr(self.state, section + "_loading"))
                self.assertEqual(self.state.session_token, "admin-token")
                async for _ in event():
                    pass
                self.assertEqual(getattr(self.state, section + "_error"), "")
                self.assertFalse(getattr(self.state, section + "_loading"))
                self.assertEqual(request.await_count, 2)
                self.assertTrue(all(call.args[0] == "GET" for call in request.await_args_list))

    async def test_user_search_uses_server_pagination_and_discards_unapproved_fields(self):
        self.state.session_token = "admin-token"
        search_result = {
            "items": [{
                "id": 22,
                "username": "viewer",
                "name": "Viewer Name",
                "role": "member",
                "account_status": "active",
                "created_at": "2026-09-01 00:00:00",
                "email": "private@example.com",
                "password": "must-not-render",
            }],
            "total": 1,
            "page": 1,
            "next_page": 0,
        }
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value=search_result)) as request:
            async for _ in self.state.search_users({
                "search": "22", "account_status": "active", "role": "member"
            }):
                pass

        request.assert_awaited_once_with(
            "GET", "/admin/users", group="social", token="admin-token",
            params={"search": "22", "page": 1, "per_page": 25,
                    "account_status": "active", "role": "member", "user_id": 22},
        )
        self.assertEqual(self.state.users[0]["username"], "viewer")
        self.assertNotIn("email", self.state.users[0])
        self.assertNotIn("password", self.state.users[0])
        self.assertEqual(self.state.users_total, 1)

    async def test_users_page_loads_and_paginates_without_a_search_term(self):
        self.state.session_token = "admin-token"
        first = {"items": [{"id": 1, "username": "admin", "name": "Admin", "role": "admin"}],
                 "total": 26, "page": 1, "next_page": 2}
        second = {"items": [{"id": 2, "username": "member", "name": "Member", "role": "member"}],
                  "total": 26, "page": 2, "next_page": 0}
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin", "username": "admin"})), \
                patch("Codeboxd_main.state.admin.request", new=AsyncMock(side_effect=[first, second])) as request:
            async for _ in self.state.guard_users_page():
                pass
            self.assertTrue(self.state.users_loaded)
            self.assertEqual(self.state.users[0]["username"], "admin")
            async for _ in self.state.change_users_page(2):
                pass

        self.assertEqual(request.await_args_list[0].kwargs["params"], {
            "search": "", "page": 1, "per_page": 25, "account_status": "", "role": "",
        })
        self.assertEqual(request.await_args_list[1].kwargs["params"], {
            "search": "", "page": 2, "per_page": 25, "account_status": "", "role": "",
        })
        self.assertEqual(self.state.users_page, 2)

    async def test_avatar_click_loads_only_the_current_admin_identity(self):
        self.state.session_token = "admin-token"
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(return_value={
                "id": 1, "role": "admin", "username": "victor"})), \
                patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value={
                    "profile": {"user_id": 1, "username": "victor", "display_name": "Victor Dev",
                                "avatar_url": "https://images.example/admin.png"},
                    "interactions": [], "followers": [], "following": []})) as request:
            async for _ in self.state.toggle_admin_identity():
                pass

        request.assert_awaited_once_with("GET", "/profiles/1", group="social", token="admin-token")
        self.assertTrue(self.state.admin_identity_open)
        self.assertEqual(self.state.admin_display_name, "Victor Dev")
        self.assertEqual(self.state.admin_username, "victor")
        self.assertEqual(self.state.admin_avatar_url, "https://images.example/admin.png")

    async def test_reopening_admin_identity_refreshes_profile_photo(self):
        self.state.session_token = "admin-token"
        identity_responses = [
            {"profile": {"user_id": 1, "username": "victor", "display_name": "Victor Dev", "avatar_url": ""}},
            {"profile": {"user_id": 1, "username": "victor", "display_name": "Victor Dev",
                          "avatar_url": "https://images.example/new-photo.png"}},
        ]
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(return_value={
                "id": 1, "role": "admin", "username": "victor"})), \
                patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                    side_effect=identity_responses)) as request:
            async for _ in self.state.toggle_admin_identity():
                pass
            async for _ in self.state.toggle_admin_identity():
                pass
            async for _ in self.state.toggle_admin_identity():
                pass

        self.assertEqual(request.await_count, 2)
        self.assertEqual(self.state.admin_avatar_url, "https://images.example/new-photo.png")

    async def test_member_cannot_load_admin_identity(self):
        self.state.session_token = "member-token"
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(return_value={
                "id": 7, "role": "member", "username": "member"})), \
                patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            events = [event async for event in self.state.toggle_admin_identity()]

        request.assert_not_awaited()
        self.assertFalse(self.state.admin_identity_open)
        self.assertTrue(events)

    async def test_user_search_rejects_member_before_reading_accounts(self):
        self.state.session_token = "member-token"
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 7, "role": "member"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            async for _ in self.state.search_users({"search": "viewer"}):
                pass

        request.assert_not_awaited()
        self.assertEqual(self.state.users, [])

    def test_user_details_panel_toggles_per_account(self):
        self.state.toggle_user_details("22")
        self.assertEqual(self.state.user_details_id, "22")
        self.state.toggle_user_details("22")
        self.assertEqual(self.state.user_details_id, "")
        self.state.toggle_user_details("23")
        self.assertEqual(self.state.user_details_id, "23")

    async def test_canceling_account_status_dialog_does_not_write(self):
        self.state.open_user_status_dialog("22", "disabled")
        self.state.close_user_status_dialog()
        self.assertEqual(self.state.user_action_id, "")
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            async for _ in self.state.confirm_user_status_change():
                pass
        request.assert_not_awaited()

    async def test_confirmed_account_status_change_uses_target_and_refreshes_users(self):
        self.state.session_token = "admin-token"
        self.state.users_query = "viewer"
        self.state.users_status_filter = ""
        self.state.users_role_filter = ""
        self.state.open_user_status_dialog("22", "disabled")
        self.state.set_user_action_reason("Repeated abuse reports")
        listed = {"items": [], "total": 0, "page": 1, "next_page": 0}
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin"}),
        ), patch(
            "Codeboxd_main.state.admin.request", new=AsyncMock(side_effect=[None, listed])
        ) as request:
            async for _ in self.state.confirm_user_status_change():
                pass

        self.assertEqual(request.await_args_list[0].args, ("PUT", "/admin/users/22/status"))
        self.assertEqual(request.await_args_list[0].kwargs["data"], {
            "account_status": "disabled", "reason": "Repeated abuse reports"
        })
        self.assertNotIn("actor_id", request.await_args_list[0].kwargs["data"])
        self.assertEqual(len(request.await_args_list), 2)
        self.assertEqual(self.state.user_action_id, "")
        self.assertEqual(self.state.users_notice, "Estado da conta atualizado e ação registrada.")

    async def test_catalog_load_filters_by_section_and_uses_server_pagination(self):
        self.state.session_token = "admin-token"
        self.state.catalog_query = "Filtro de outra aba"
        self.state.catalog_page = 4
        catalog_result = {
            "items": [{
                "id": 42,
                "identity_key": "tmdb:movie:329865",
                "external_source": "tmdb",
                "external_id": "329865",
                "media_type": "movie",
                "title": "Arrival",
                "description": "A local description",
                "cover_url": "https://images.example/arrival.jpg",
                "year": 2016,
                "details": {"private_provider_data": "not used"},
            }],
            "total": 1,
            "page": 1,
            "next_page": 0,
        }
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value=catalog_result)) as request:
            async for _ in self.state.load_catalog_movies():
                pass

        request.assert_awaited_once_with(
            "GET", "/admin/catalog", group="social", token="admin-token",
            params={"media_type": "movie", "search": "", "page": 1, "per_page": 35},
        )
        self.assertEqual(self.state.catalog_items[0]["identity_key"], "tmdb:movie:329865")
        self.assertNotIn("details", self.state.catalog_items[0])
        self.assertEqual(self.state.catalog_total, 1)

    async def test_member_cannot_read_administrative_catalog(self):
        self.state.session_token = "member-token"
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 7, "role": "member"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            async for _ in self.state.load_catalog_books():
                pass

        request.assert_not_awaited()
        self.assertEqual(self.state.catalog_items, [])

    async def test_open_each_catalog_tab_lists_first_page_without_old_filters(self):
        self.state.session_token = 'admin-token'
        for kind, loader in [('movie', self.state.load_catalog_movies),
                             ('series', self.state.load_catalog_series),
                             ('book', self.state.load_catalog_books),
                             ('anime', self.state.load_catalog_anime)]:
            with self.subTest(kind=kind):
                self.state.catalog_query = 'Filtro anterior'
                self.state.catalog_page = 9
                result = {'items': [{'id': 1, 'title': 'Obra cadastrada', 'media_type': kind}],
                          'total': 1, 'page': 1, 'next_page': 0}
                with patch('Codeboxd_main.state.session.request', new=AsyncMock(return_value={'id': 1, 'role': 'admin'})), \
                        patch('Codeboxd_main.state.admin.request', new=AsyncMock(return_value=result)) as request:
                    async for _ in loader():
                        pass
                self.assertEqual(request.await_args.kwargs['params'],
                     {'media_type': kind, 'search': '', 'page': 1,
                      'per_page': 35})
                self.assertEqual(self.state.catalog_items[0]['title'], 'Obra cadastrada')

    async def test_show_all_catalog_clears_search_and_search_still_filters(self):
        self.state.session_token = 'admin-token'
        self.state.catalog_type = 'book'
        result = {'items': [], 'total': 0, 'page': 1, 'next_page': 0}
        with patch('Codeboxd_main.state.session.request', new=AsyncMock(return_value={'id': 1, 'role': 'admin'})), \
                patch('Codeboxd_main.state.admin.request', new=AsyncMock(return_value=result)) as request:
            async for _ in self.state.search_catalog({'search': 'Duna'}):
                pass
            self.assertEqual(request.await_args.kwargs['params']['search'], 'Duna')
            async for _ in self.state.show_all_catalog():
                pass
            self.assertEqual(request.await_args.kwargs['params']['search'], '')
            self.assertEqual(self.state.catalog_query, '')

    async def test_catalog_keeps_real_counts_for_small_empty_and_rate_limited_results(self):
        self.state.session_token = 'admin-token'
        small = {'items': [{'id': 1, 'title': 'Only one', 'media_type': 'movie'}],
                 'total': 1, 'page': 1, 'next_page': 0}
        empty = {'items': [], 'total': 0, 'page': 1, 'next_page': 0}
        with patch('Codeboxd_main.state.session.request', new=AsyncMock(
                return_value={'id': 1, 'role': 'admin'})), \
                patch('Codeboxd_main.state.admin.request', new=AsyncMock(
                    side_effect=[small, empty, APIError('Rate limited', 429)])) as request:
            async for _ in self.state.load_catalog_movies():
                pass
            self.assertEqual(len(self.state.catalog_items), 1)
            self.assertEqual(self.state.catalog_total, 1)
            async for _ in self.state.load_catalog_movies():
                pass
            self.assertEqual(self.state.catalog_items, [])
            self.assertEqual(self.state.catalog_total, 0)
            async for _ in self.state.load_catalog_movies():
                pass

        self.assertEqual(request.await_count, 3)
        self.assertEqual(self.state.catalog_error, 'Rate limited')
        self.assertEqual(self.state.session_token, 'admin-token')

    async def test_invalid_catalog_year_preserves_editor_and_does_not_write(self):
        self.state.catalog_edit_id = "42"
        self.state.catalog_edit_title = "Arrival"
        self.state.catalog_edit_year = "2201"
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            async for _ in self.state.save_catalog_edit():
                pass

        request.assert_not_awaited()
        self.assertEqual(self.state.catalog_edit_id, "42")
        self.assertEqual(self.state.catalog_error, "Informe um ano entre 1800 e 2200.")

    async def test_catalog_update_preserves_external_identity_and_refreshes_current_page(self):
        self.state.session_token = "admin-token"
        self.state.catalog_type = "movie"
        self.state.catalog_query = "Arrival"
        self.state.catalog_edit_id = "42"
        self.state.catalog_edit_title = "Arrival updated"
        self.state.catalog_edit_description = "Corrected text"
        self.state.catalog_edit_cover = "https://images.example/new.jpg"
        self.state.catalog_edit_year = "2016"
        empty_page = {"items": [], "total": 0, "page": 1, "next_page": 0}
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(side_effect=[None, empty_page])) as request:
            async for _ in self.state.save_catalog_edit():
                pass

        self.assertEqual(request.await_args_list[0].args, ("PUT", "/admin/catalog/42"))
        self.assertEqual(request.await_args_list[0].kwargs["data"], {
            "title": "Arrival updated", "description": "Corrected text",
            "cover_url": "https://images.example/new.jpg", "year": 2016,
        })
        self.assertNotIn("identity_key", request.await_args_list[0].kwargs["data"])
        self.assertEqual(len(request.await_args_list), 2)
        self.assertEqual(self.state.catalog_notice, "Obra atualizada.")
        self.assertEqual(self.state.catalog_edit_id, "")

    async def test_catalog_keeps_saved_ids_for_initial_search_and_later_pages(self):
        self.state.catalog_type = "movie"
        pages = [
            {"items": [{"id": 10, "title": "Initial", "external_source": None, "external_id": None}],
             "total": 2, "page": 1, "next_page": 2},
            {"items": [{"id": 36, "title": "Later", "external_source": None, "external_id": None}],
             "total": 2, "page": 2, "next_page": 0},
            {"items": [{"id": 91, "title": "Search result", "external_source": "tmdb", "external_id": "91"}],
             "total": 1, "page": 1, "next_page": 0},
        ]
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock(side_effect=pages)) as request:
            self.state.catalog_page = 1
            self.state.catalog_query = ""
            await self.state._fetch_catalog()
            self.assertEqual(self.state.catalog_items[0]["id"], "10")
            self.state.catalog_page = 2
            await self.state._fetch_catalog()
            later_item = self.state.catalog_items[0]
            self.assertEqual(later_item["id"], "36")
            self.state.open_catalog_editor(later_item)
            self.assertEqual(self.state.catalog_edit_id, "36")
            self.state.open_catalog_delete(later_item)
            self.assertEqual(self.state.catalog_delete_id, "36")
            self.state.catalog_query = "Search result"
            self.state.catalog_page = 1
            await self.state._fetch_catalog()

        self.assertEqual(self.state.catalog_items[0]["id"], "91")
        self.state.open_catalog_editor(self.state.catalog_items[0])
        self.assertEqual(self.state.catalog_edit_id, "91")
        self.assertEqual(request.await_count, 3)

    async def test_catalog_loading_deadline_clears_spinner_and_reports_timeout(self):
        self.state.session_token = "admin-token"
        async def hang():
            await asyncio.sleep(1)
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin"})), \
             patch("Codeboxd_main.state.admin.ADMIN_CATALOG_LOAD_DEADLINE_SECONDS", 0.01), \
             patch.object(AdminState, "_fetch_catalog", new=AsyncMock(side_effect=hang)):
            async for _ in self.state.load_catalog_movies():
                pass

        self.assertFalse(self.state.catalog_loading)
        self.assertIn("tempo limite", self.state.catalog_error)

    async def test_catalog_fetch_completes_before_optional_admin_profile_read(self):
        self.state.session_token = "admin-token"
        self.state.admin_identity_loaded = False
        catalog_page = {"items": [{"id": 52, "title": "Available now"}],
                        "total": 1, "page": 1, "next_page": 0}
        profile = {"profile": {"user_id": 1, "username": "admin", "display_name": "Admin",
                               "avatar_url": "https://images.example/admin.png"},
                   "interactions": [], "followers": [], "following": []}
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin", "username": "admin"})), \
             patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                 side_effect=[catalog_page, profile])) as request:
            async for _ in self.state.load_catalog_movies():
                pass

        self.assertEqual(request.await_args_list[0].args, ("GET", "/admin/catalog"))
        self.assertEqual(request.await_args_list[1].args, ("GET", "/profiles/1"))
        self.assertEqual(self.state.catalog_items[0]["title"], "Available now")
        self.assertFalse(self.state.catalog_loading)
        self.assertEqual(self.state.admin_avatar_url, "https://images.example/admin.png")

    async def test_provider_supplement_timeout_keeps_xano_catalog_rows_visible(self):
        self.state.catalog_type = "book"
        saved_row = {"id": 73, "title": "Saved from Xano", "media_type": "book",
                     "external_source": "openlibrary", "external_id": "OL73W"}
        async def hang(*args, **kwargs):
            await asyncio.sleep(1)
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value={
                "items": [saved_row], "total": 1, "page": 1, "next_page": 0})), \
             patch("Codeboxd_main.state.admin.ADMIN_CATALOG_ENRICHMENT_DEADLINE_SECONDS", 0.01), \
             patch("Codeboxd_main.state.admin.catalog.search_one", new=AsyncMock(side_effect=hang)):
            await self.state._fetch_catalog()

        self.assertEqual(self.state.catalog_items[0]["title"], "Saved from Xano")
        self.assertIn("Open Library", self.state.catalog_external_notice)
        self.assertIn("continua", self.state.catalog_external_notice)

    async def test_empty_book_list_surfaces_openlibrary_failure(self):
        self.state.catalog_type = "book"
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value={
                "items": [], "total": 0, "page": 1, "next_page": 0})), \
             patch("Codeboxd_main.state.admin.catalog.search_one", new=AsyncMock(
                 side_effect=APIError("Open Library: não foi possível conectar."))):
            await self.state._fetch_catalog()

        self.assertEqual(self.state.catalog_items, [])
        self.assertIn("Open Library", self.state.catalog_external_notice)
        self.assertIn("não foi possível conectar", self.state.catalog_external_notice)

    async def test_catalog_unexpected_exception_clears_spinner_and_shows_safe_error(self):
        self.state.session_token = "admin-token"
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin"})), \
             patch.object(AdminState, "_fetch_catalog", new=AsyncMock(
                 side_effect=RuntimeError("private backend detail"))):
            async for _ in self.state.load_catalog_movies():
                pass

        self.assertFalse(self.state.catalog_loading)
        self.assertEqual(self.state.catalog_error, "Não foi possível carregar as obras. Tente novamente.")
        self.assertNotIn("private backend detail", self.state.catalog_error)

    async def test_delete_from_later_catalog_page_refreshes_state_without_page_reload(self):
        self.state.session_token = "admin-token"
        self.state.catalog_type = "movie"
        self.state.catalog_page = 2
        later_page = {"items": [{"id": 36, "title": "Temporary", "external_source": None,
                                  "external_id": None}], "total": 1, "page": 2, "next_page": 0}
        refreshed_page = {"items": [], "total": 0, "page": 2, "next_page": 0}
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin"})), \
             patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                 side_effect=[later_page, {"success": True, "id": 36}, refreshed_page])) as request:
            await self.state._fetch_catalog()
            item = self.state.catalog_items[0]
            self.state.open_catalog_delete(item)
            async for _ in self.state.confirm_catalog_delete():
                pass

        self.assertEqual(request.await_args_list[1].args, ("DELETE", "/admin/catalog/36"))
        self.assertEqual(request.await_args_list[2].args, ("GET", "/admin/catalog"))
        self.assertEqual(self.state.catalog_items, [])
        self.assertEqual(self.state.catalog_notice, "“Temporary” foi excluída.")

    async def test_edit_and_delete_work_for_manual_and_provider_works_in_all_list_paths(self):
        cases = [("initial", 1, "", 101, None, None),
                 ("search", 1, "API result", 202, "tmdb", "202"),
                 ("later", 2, "", 303, "openlibrary", "OL303W")]
        for label, page, query, record_id, source, external_id in cases:
            with self.subTest(source=label):
                path = AdminState.get_full_name().split(".")
                state = rx.State(_reflex_internal_init=True).get_substate(path)
                state.session_token = "admin-token"
                state.admin_identity_loaded = True
                state._admin_identity_token = "admin-token"
                state.catalog_type = "movie"
                state.catalog_page = page
                state.catalog_query = query
                listed = {"items": [{"id": record_id, "title": f"Work {label}",
                                     "external_source": source, "external_id": external_id}],
                          "total": 1, "page": page, "next_page": 0}
                empty = {"items": [], "total": 0, "page": page, "next_page": 0}
                with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                        return_value={"id": 1, "role": "admin"})), \
                     patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                         side_effect=[listed, None, listed, {"success": True, "id": record_id}, empty])) as request:
                    await state._fetch_catalog()
                    item = state.catalog_items[0]
                    state.open_catalog_editor(item)
                    state.set_catalog_edit_title(f"Edited {label}")
                    async for _ in state.save_catalog_edit():
                        pass
                    state.open_catalog_delete(state.catalog_items[0])
                    async for _ in state.confirm_catalog_delete():
                        pass

                self.assertEqual(request.await_args_list[1].args,
                                 ("PUT", f"/admin/catalog/{record_id}"))
                self.assertEqual(request.await_args_list[3].args,
                                 ("DELETE", f"/admin/catalog/{record_id}"))
                self.assertEqual(state.catalog_items, [])
                self.assertIn("foi excluída", state.catalog_notice)

    async def test_manual_catalog_delete_requires_confirmation_and_refreshes_list(self):
        self.state.session_token = "admin-token"
        self.state.catalog_delete_id = "42"
        self.state.catalog_delete_title = "Temporary manual title"
        empty_page = {"items": [], "total": 0, "page": 1, "next_page": 0}
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin"})), \
             patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                 side_effect=[{"success": True, "id": 42}, empty_page])) as request:
            async for _ in self.state.confirm_catalog_delete():
                pass

        self.assertEqual(request.await_args_list[0].args, ("DELETE", "/admin/catalog/42"))
        self.assertEqual(request.await_args_list[0].kwargs["token"], "admin-token")
        self.assertEqual(request.await_args_list[1].args, ("GET", "/admin/catalog"))
        self.assertEqual(self.state.catalog_notice, "“Temporary manual title” foi excluída.")
        self.assertEqual(self.state.catalog_delete_id, "")

    async def test_cancel_manual_catalog_delete_sends_no_request(self):
        self.state.catalog_delete_id = "42"
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            self.state.close_catalog_delete()

        request.assert_not_awaited()
        self.assertEqual(self.state.catalog_delete_id, "")

    async def test_delete_error_keeps_manual_catalog_item_and_displays_message(self):
        self.state.session_token = "admin-token"
        self.state.catalog_delete_id = "42"
        self.state.catalog_delete_title = "Linked manual title"
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(
                return_value={"id": 1, "role": "admin"})), \
             patch("Codeboxd_main.state.admin.request", new=AsyncMock(
                 side_effect=APIError("A obra possui vínculos e não pode ser excluída.", 400))) as request:
            async for _ in self.state.confirm_catalog_delete():
                pass

        request.assert_awaited_once()
        self.assertEqual(self.state.catalog_delete_id, "42")
        self.assertIn("vínculos", self.state.catalog_error)

    def test_delete_dialog_opens_for_any_saved_catalog_item_by_internal_id(self):
        self.state.open_catalog_delete({"id": "42", "title": "Manual", "external_source": "", "external_id": ""})
        self.assertEqual(self.state.catalog_delete_id, "42")
        self.state.open_catalog_delete({"id": "43", "title": "Provider", "external_source": "tmdb", "external_id": "7"})
        self.assertEqual(self.state.catalog_delete_id, "43")
        self.assertEqual(self.state.catalog_delete_title, "Provider")
        self.state.open_catalog_delete({"id": "", "title": "Unstored provider result", "external_source": "tmdb", "external_id": "8"})
        self.assertEqual(self.state.catalog_delete_id, "43")
        self.assertIn("Cadastre", self.state.catalog_error)

    async def test_catalog_creation_reuses_existing_identity(self):
        self.state.session_token = "admin-token"
        item = {"id": 42, "title": "Arrival", "media_type": "movie", "external_source": "tmdb", "external_id": "329865", "year": 2016}
        with patch("Codeboxd_main.state.session.request", new=AsyncMock(return_value={"id": 1, "role": "admin"})), patch(
            "Codeboxd_main.state.admin.request", new=AsyncMock(return_value={"success": True, "created": False, "item": item})
        ) as request:
            async for _ in self.state.create_catalog_item({"external_source": "tmdb", "external_id": "329865", "title": "Arrival", "year": "2016"}):
                pass
        request.assert_awaited_once()
        self.assertEqual(request.await_args.args[:2], ("POST", "/admin/catalog"))
        self.assertEqual(self.state.catalog_edit_id, "42")
        self.assertIn("já existe", self.state.catalog_notice)

    async def test_catalog_creation_rejects_source_mismatched_to_section(self):
        self.state.catalog_type = "book"
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            async for _ in self.state.create_catalog_item({"external_source": "tmdb", "external_id": "42", "title": "Book"}):
                pass
        request.assert_not_awaited()
        self.assertIn("não corresponde", self.state.catalog_error)

    async def test_reports_use_server_filters_and_sanitize_snapshot_for_display(self):
        self.state.session_token = "admin-token"
        payload = {
            "items": [{
                "id": 5, "created_at": "2026-09-26", "reporter_user_id": 8,
                "target_type": "message", "target_id": "abc", "reason": "spam",
                "description": "Unwanted message", "target_snapshot": {"body": "text", "sender_name": "User"},
                "status": "pending", "reviewer_user_id": None, "decision": None,
                "reviewed_at": None, "auth_token": "must-not-render",
            }],
            "total": 1, "page": 1, "next_page": 0,
        }
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(return_value=payload)) as request:
            async for _ in self.state.load_reports():
                pass

        request.assert_awaited_once_with(
            "GET", "/admin/reports", group="social", token="admin-token",
            params={"status": "pending", "target_type": "", "reason": "", "page": 1, "per_page": 25},
        )
        self.assertEqual(self.state.reports[0]["target_snapshot"], '{"body": "text", "sender_name": "User"}')
        self.assertNotIn("auth_token", self.state.reports[0])

    async def test_member_cannot_read_reports(self):
        self.state.session_token = "member-token"
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 7, "role": "member"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            async for _ in self.state.load_reports():
                pass

        request.assert_not_awaited()
        self.assertEqual(self.state.reports, [])

    async def test_report_decision_is_explicit_and_does_not_send_actor_identity(self):
        self.state.session_token = "admin-token"
        self.state.report_review_id = "5"
        self.state.report_review_status = "resolved"
        self.state.report_review_decision = "Reviewed and resolved"
        empty_page = {"items": [], "total": 0, "page": 1, "next_page": 0}
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(side_effect=[None, empty_page])) as request:
            async for _ in self.state.save_report_review():
                pass

        self.assertEqual(request.await_args_list[0].args, ("PUT", "/admin/reports/5"))
        self.assertEqual(request.await_args_list[0].kwargs["data"], {
            "status": "resolved", "decision": "Reviewed and resolved"
        })
        self.assertEqual(len(request.await_args_list), 2)
        self.assertEqual(self.state.reports_notice, "Revisão registrada na auditoria.")
        self.assertEqual(self.state.report_review_id, "")


if __name__ == "__main__":
    unittest.main()
