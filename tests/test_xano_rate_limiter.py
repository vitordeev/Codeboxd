"""Ritmo de pedidos ao Xano (change reduzir-429-xano-producao)."""
import os
import unittest
from unittest.mock import AsyncMock, patch

import httpx

from Codeboxd_main.services import api


class RateLimiterTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.calls = []
        original = httpx.AsyncClient

        def factory(*args, **kwargs):
            kwargs['transport'] = httpx.MockTransport(lambda r: (self.calls.append(r), httpx.Response(200, json=[]))[1])
            return original(*args, **kwargs)
        for p in (patch.object(api.httpx, 'AsyncClient', side_effect=factory),
                  patch.object(api, 'base_url', return_value='https://fixture.test'),
                  patch.dict(os.environ, {'XANO_RATE_LIMIT_PER_20S': '3'})):
            p.start(); self.addCleanup(p.stop)
        self.clock = 1000.0
        clock = patch.object(api, '_now', side_effect=lambda: self.clock)
        clock.start(); self.addCleanup(clock.stop)
        self.sleeps = []

        async def fake_sleep(seconds):
            self.sleeps.append(seconds); self.clock += seconds
        sleep = patch.object(api.asyncio, 'sleep', side_effect=fake_sleep)
        sleep.start(); self.addCleanup(sleep.stop)

    async def test_requests_within_budget_do_not_wait(self):
        for _ in range(3):
            await api.request('GET', '/media')
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.sleeps, [])

    async def test_excess_request_waits_for_window_slot(self):
        for _ in range(3):
            await api.request('GET', '/media')
        self.clock += 15
        await api.request('POST', '/posts', data={'body': 'x'})
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(self.sleeps, [5])

    async def test_wait_up_to_fifteen_seconds_still_sends(self):
        for _ in range(3):
            await api.request('GET', '/media')
        self.clock += 5
        await api.request('GET', '/feed')
        self.assertEqual(self.sleeps, [15])
        self.assertEqual(len(self.calls), 4)

    async def test_long_wait_fails_locally_without_calling_provider(self):
        for _ in range(3):
            await api.request('GET', '/media')
        with self.assertRaises(api.APIError) as error:
            await api.request('GET', '/feed')
        self.assertEqual(error.exception.status, 429)
        self.assertEqual(error.exception.retry_after, 20)
        self.assertIn('Muitas solicitações', str(error.exception))
        self.assertEqual(len(self.calls), 3)

    async def test_window_frees_after_twenty_seconds(self):
        for _ in range(3):
            await api.request('GET', '/media')
        self.clock += 20
        for _ in range(3):
            await api.request('GET', '/media')
        self.assertEqual(len(self.calls), 6)
        self.assertEqual(self.sleeps, [])

    async def test_zero_disables_limiter(self):
        with patch.dict(os.environ, {'XANO_RATE_LIMIT_PER_20S': '0'}):
            for _ in range(15):
                await api.request('GET', '/media')
        self.assertEqual(len(self.calls), 15)

    def test_invalid_or_missing_value_uses_default(self):
        with patch.dict(os.environ, {'XANO_RATE_LIMIT_PER_20S': 'abc'}):
            self.assertEqual(api.rate_limit_per_window(), 10)
        env = dict(os.environ); env.pop('XANO_RATE_LIMIT_PER_20S', None)
        with patch.dict(os.environ, env, clear=True):
            self.assertEqual(api.rate_limit_per_window(), 10)


if __name__ == '__main__':
    unittest.main()
