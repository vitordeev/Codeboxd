import unittest
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.social import SocialState


class FeedResponseFormatTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.state = rx.State(_reflex_internal_init=True).get_substate(
            SocialState.get_full_name().split('.')
        )
        self.state.user_id = 1

    async def _refresh_with_feed_response(self, feed_response):
        async def call(method, path, **kwargs):
            if path == '/feed':
                return feed_response
            if path in ('/posts', '/likes'):
                return []
            raise AssertionError(path)

        with patch.object(SocialState, '_call', new=AsyncMock(side_effect=call)):
            await self.state._refresh_posts()

    async def test_accepts_direct_list(self):
        await self._refresh_with_feed_response([
            {'id': 1, 'user_id': 2, 'body': 'Feed post', 'created_at': 1}
        ])
        self.assertEqual([post['id'] for post in self.state.posts], ['1'])

    async def test_accepts_items_envelope(self):
        await self._refresh_with_feed_response({
            'items': [{'id': 2, 'user_id': 2, 'body': 'Feed post', 'created_at': 1}]
        })
        self.assertEqual([post['id'] for post in self.state.posts], ['2'])

    async def test_accepts_only_public_rows_envelope(self):
        await self._refresh_with_feed_response({
            'public_rows': [{'id': 3, 'user_id': 2, 'body': 'Feed post', 'created_at': 1}]
        })
        self.assertEqual([post['id'] for post in self.state.posts], ['3'])

    async def test_rejects_malformed_objects(self):
        malformed = (
            {'public_rows': [], 'metadata': {}},
            {'public_rows': 'not-a-list'},
            {'public_rows': [None]},
            {'items': 'not-a-list'},
            {'unexpected': []},
        )
        for response in malformed:
            with self.subTest(response=response), self.assertRaisesRegex(
                    APIError, 'formato inesperado'):
                await self._refresh_with_feed_response(response)


if __name__ == '__main__':
    unittest.main()
