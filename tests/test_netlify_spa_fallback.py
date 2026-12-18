"""Reescrita de rotas dinâmicas no Netlify (configurar-fallback-rotas-netlify)."""
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _config():
    with open(ROOT / "netlify.toml", "rb") as fh:
        return tomllib.load(fh)


class NetlifySpaFallbackTests(unittest.TestCase):
    def test_rotas_dinamicas_reescritas_para_fallback_spa(self):
        regras = [r for r in _config().get("redirects", []) if r.get("from") == "/*"]
        self.assertEqual(len(regras), 1)
        regra = regras[0]
        self.assertEqual(regra["to"], "/404.html")
        self.assertEqual(regra["status"], 200)
        self.assertFalse(regra.get("force", False))

    def test_build_publica_diretorio_que_recebe_404_do_reflex(self):
        self.assertEqual(_config()["build"]["publish"], ".web/build/client")


if __name__ == "__main__":
    unittest.main()
