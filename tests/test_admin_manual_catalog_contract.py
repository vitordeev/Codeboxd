import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services import catalog
from Codeboxd_main.state.admin import AdminState
from Codeboxd_main.state.social import SocialState, present_media

ROOT = Path(__file__).resolve().parents[1]


class ManualCatalogTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        path = AdminState.get_full_name().split(".")
        self.state = rx.State(_reflex_internal_init=True).get_substate(path)
        self.state.session_token = "admin-token"
        self.state.admin_identity_loaded = True
        self.state._admin_identity_token = "admin-token"
        self.state.catalog_type = "book"

    async def test_manual_creation_needs_no_external_id_and_persists_in_admin_catalog(self):
        responses = [
            {"success": True, "created": True, "item": {
                "id": 17, "identity_key": "manual:book:uuid", "external_source": None,
                "external_id": None, "media_type": "book", "title": "Livro manual",
            }},
            {"items": [{"id": 17, "identity_key": "manual:book:uuid",
                         "external_source": None, "external_id": None,
                         "media_type": "book", "title": "Livro manual"}],
             "total": 1, "page": 1, "next_page": 0},
        ]
        with patch(
            "Codeboxd_main.state.session.request",
            new=AsyncMock(return_value={"id": 1, "role": "admin", "account_status": "active"}),
        ), patch("Codeboxd_main.state.admin.request", new=AsyncMock(side_effect=responses)) as request, \
             patch("Codeboxd_main.state.admin.catalog.search_one", new=AsyncMock(return_value=[])):
            async for _ in self.state.create_catalog_item({
                "external_source": "manual", "external_id": "", "title": "Livro manual",
            }):
                pass

        payload = request.await_args_list[0].kwargs["data"]
        self.assertEqual(payload["external_source"], "manual")
        self.assertNotIn("external_id", payload)
        self.assertEqual(self.state.catalog_items[0]["id"], "17")
        self.assertEqual(self.state.catalog_items[0]["external_source"], "")

    async def test_manual_creation_rejects_empty_title_without_request(self):
        with patch("Codeboxd_main.state.admin.request", new=AsyncMock()) as request:
            async for _ in self.state.create_catalog_item({"external_source": "manual"}):
                pass
        request.assert_not_awaited()

    def test_manual_media_has_internal_identity_and_no_external_provider(self):
        item = present_media({"id": 17, "identity_key": "manual:book:uuid",
                              "external_source": None, "external_id": None,
                              "media_type": "book", "title": "Livro manual"})
        self.assertEqual(item["id"], "17")
        self.assertEqual(item["source"], "")
        self.assertEqual(item["external_id"], "")

    async def test_manual_catalog_result_opens_detail_by_internal_id(self):
        root = rx.State(_reflex_internal_init=True)
        root.router.url.path = "/obra"
        state = root.get_substate(SocialState.get_full_name().split("."))
        state._results = {"manual:book:uuid": {
            "id": "17", "identity_key": "manual:book:uuid", "external_source": "",
            "external_id": "", "media_type": "book", "title": "Livro manual",
        }}

        result = await state.open_result("manual:book:uuid")

        self.assertIn("/obra/17", str(result))

    async def test_manual_detail_fetch_uses_internal_media_endpoint(self):
        root = rx.State(_reflex_internal_init=True)
        root.router.url.path = "/obra/17"
        state = root.get_substate(SocialState.get_full_name().split("."))
        record = {"id": 17, "identity_key": "manual:book:uuid", "external_source": None,
                  "external_id": None, "media_type": "book", "title": "Livro manual"}
        with patch.object(SocialState, "_validate_navigation_session", new=AsyncMock(return_value=False)), \
             patch.object(SocialState, "_call", new=AsyncMock(return_value=record)) as request, \
             patch("Codeboxd_main.services.catalog.trailers", new=AsyncMock(return_value=[])), \
             patch("Codeboxd_main.services.catalog.availability", new=AsyncMock(return_value=[])), \
             patch("Codeboxd_main.services.catalog.recommendations", new=AsyncMock(return_value=[])), \
             patch("Codeboxd_main.services.catalog.reviews", new=AsyncMock(return_value=[])):
            async for _ in state._media_updates(False):
                pass

        request.assert_any_await("GET", "/media/17")
        self.assertEqual(state.selected["id"], "17")
        self.assertEqual(state.selected["title"], "Livro manual")

    def test_xano_endpoint_and_schema_support_manual_identity(self):
        endpoint = (ROOT / "xano/api/codeboxd/admin_catalog_POST.xs").read_text(encoding="utf-8")
        schema = (ROOT / "xano/table/media.xs").read_text(encoding="utf-8")
        self.assertIn("text external_id?", endpoint)
        self.assertIn("i.external_source === 'manual'", endpoint)
        self.assertIn('"manual:" ~ $input.media_type ~ ":" ~ $manual_uuid', endpoint)
        self.assertIn("text external_source?", schema)
        self.assertIn("text external_id?", schema)
        self.assertIn('field: [{name: "identity_key", op: "asc"}]', schema)

    def test_catalog_delete_contract_uses_internal_id_for_all_origins_and_blocks_references(self):
        endpoint = (ROOT / "xano/api/codeboxd/admin_catalog_id_DELETE.xs").read_text(encoding="utf-8")
        self.assertIn('query "admin/catalog/{id}" verb=DELETE', endpoint)
        self.assertIn('Security/require_current_session', endpoint)
        self.assertIn('$actor.role == "admin"', endpoint)
        self.assertIn('lock = true', endpoint)
        self.assertIn('field_value = $input.id', endpoint)
        self.assertNotIn("startsWith('manual:')", endpoint)
        self.assertNotIn('$record.external_source == null', endpoint)
        self.assertNotIn('$record.external_id == null', endpoint)
        for table in ("user_media_interaction", "user_media_list_status", "user_list_item", "post", "report"):
            self.assertIn(f"db.query {table}", endpoint)
        for table in ("user_media_interaction", "user_media_list_status", "user_list_item", "post"):
            self.assertIn(f"$db.{table}.media_id == $record.id", endpoint)
        self.assertIn('$db.report.target_type == "media"', endpoint)
        self.assertIn("$db.report.target_id == $record_id_text", endpoint)
        self.assertIn("db.del media", endpoint)
        self.assertNotRegex(endpoint, r"db\.del\s+(user_media_interaction|user_media_list_status|user_list_item|post)")

    async def test_provider_enrichment_skips_manual_media(self):
        item = {"id": 17, "external_source": None, "external_id": None, "media_type": "book"}
        with patch("Codeboxd_main.services.catalog.fetch", new=AsyncMock()) as fetch, \
             patch("Codeboxd_main.services.catalog.kitsu_fetch", new=AsyncMock()) as kitsu_fetch:
            self.assertEqual(await catalog.recommendations(item), [])
            self.assertEqual(await catalog.reviews(item), [])
            self.assertEqual(await catalog.trailers(item), [])
            self.assertEqual(await catalog.availability(item), [])
        fetch.assert_not_awaited()
        kitsu_fetch.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
