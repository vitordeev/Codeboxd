"""Cache de navegação contra o limite do Xano (change reduzir-429-xano-producao)."""
import unittest
from unittest.mock import AsyncMock, patch

import reflex as rx

from Codeboxd_main.services.api import APIError
from Codeboxd_main.state.social import SocialState


def state(token='fixture-a'):
    result = rx.State(_reflex_internal_init=True).get_substate(SocialState.get_full_name().split('.'))
    result.session_token = token
    return result


class NavigationCache429Tests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.clock = 1000.0
        p = patch('Codeboxd_main.state.social.time.monotonic', side_effect=lambda: self.clock)
        p.start(); self.addCleanup(p.stop)

    async def test_blocks_are_cached_and_cleared_by_a_write(self):
        current = state()
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(return_value=[])) as transport:
            await current._call('GET', '/blocks', paginate=False)
            await current._call('GET', '/blocks', paginate=False)
            self.assertEqual(transport.await_count, 1)
            await current._call('PUT', '/blocks/9')
            await current._call('GET', '/blocks', paginate=False)
        self.assertEqual(transport.await_count, 3)

    async def test_reference_reads_last_a_minute_and_others_fifteen_seconds(self):
        current = state()
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(return_value=[])) as transport:
            for path in ('/media', '/profiles', '/feed'):
                await current._call('GET', path)
            self.clock += 30
            for path in ('/media', '/profiles', '/feed'):
                await current._call('GET', path)
            self.assertEqual(transport.await_count, 4)  # only /feed expired
            self.clock += 31
            await current._call('GET', '/media')
        self.assertEqual(transport.await_count, 5)

    async def test_search_is_never_cached(self):
        current = state()
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(return_value=[])) as transport:
            await current._call('GET', '/media', params={'search': 'x'})
            await current._call('GET', '/media', params={'search': 'x'})
        self.assertEqual(transport.await_count, 2)

    async def test_rate_limited_read_returns_last_copy_of_same_session(self):
        current = state()
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(return_value=[{'id': 1}])):
            await current._call('GET', '/feed')
        self.clock += 60
        limited = AsyncMock(side_effect=APIError('Muitas solicitações.', 429, 20))
        with patch('Codeboxd_main.state.social.request', new=limited):
            self.assertEqual(await current._call('GET', '/feed'), [{'id': 1}])
        limited.assert_awaited_once()

    async def test_last_copy_is_only_for_429_and_expires(self):
        current = state()
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(return_value=[{'id': 1}])):
            await current._call('GET', '/feed')
        self.clock += 60
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(side_effect=APIError('x', 500))):
            with self.assertRaises(APIError): await current._call('GET', '/feed')
        self.clock += 300
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(side_effect=APIError('x', 429, 20))):
            with self.assertRaises(APIError): await current._call('GET', '/feed')

    async def test_last_copy_is_dropped_after_write_and_not_shared_between_accounts(self):
        current = state()
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(return_value=[{'id': 1}])):
            await current._call('GET', '/feed')
            await current._call('POST', '/posts', data={'body': 'x'})
        limited = AsyncMock(side_effect=APIError('x', 429, 20))
        with patch('Codeboxd_main.state.social.request', new=limited):
            with self.assertRaises(APIError): await current._call('GET', '/feed')
        other = state('fixture-b')
        with patch('Codeboxd_main.state.social.request', new=AsyncMock(return_value=[{'id': 2}])):
            await other._call('GET', '/feed')
        current.session_token = 'fixture-b'
        with patch('Codeboxd_main.state.social.request', new=limited):
            with self.assertRaises(APIError): await current._call('GET', '/feed')


if __name__ == '__main__':
    unittest.main()
