"""Diálogo "Editar perfil": fecha após salvar com sucesso e permanece aberto em erro."""
import unittest
from pathlib import Path
from unittest.mock import AsyncMock

from Codeboxd_main.services.api import APIError
from tests.test_profile_banner import ProfileBannerStateTests

ROOT = Path(__file__).resolve().parents[1]


class ProfileEditorCloseTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        base = ProfileBannerStateTests()
        base.setUp()
        self.base = base
        self.state = base.state
        self.state.set_profile_editor_open(True)

    async def test_successful_save_closes_editor(self):
        await self.base.save()
        self.assertFalse(self.state.profile_editor_open)
        self.assertEqual(self.state.notice, 'Perfil atualizado.')

    async def test_invalid_username_keeps_editor_open(self):
        self.base.form = {**self.base.form, 'username': 'x'}
        call = AsyncMock()
        await self.base.save(call=call)
        call.assert_not_awaited()
        self.assertTrue(self.state.profile_editor_open)
        self.assertIn('inválido', self.state.notice)

    async def test_api_failure_keeps_editor_open_with_error(self):
        await self.base.save(call=AsyncMock(side_effect=APIError('simulated failure', 503)))
        self.assertTrue(self.state.profile_editor_open)
        self.assertEqual(self.state.notice, 'simulated failure')

    def test_reopening_clears_previous_notice(self):
        self.state.notice = 'Perfil atualizado.'
        self.state.set_profile_editor_open(False)
        self.assertEqual(self.state.notice, 'Perfil atualizado.')
        self.state.set_profile_editor_open(True)
        self.assertEqual(self.state.notice, '')
        self.assertTrue(self.state.profile_editor_open)

    def test_dialog_is_controlled_by_state(self):
        source = (ROOT / 'Codeboxd_main' / 'pages' / 'social.py').read_text(encoding='utf-8')
        self.assertIn('open=S.profile_editor_open,on_open_change=S.set_profile_editor_open', source)


if __name__ == '__main__':
    unittest.main()
