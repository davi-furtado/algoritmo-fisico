import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docs"))

import generate


class TestDocumentacao(unittest.TestCase):
    def test_documento_esta_atualizado(self):
        atual = generate.DESTINO.read_text(encoding="utf-8")
        self.assertEqual(atual, generate.gerar(), "Rode: uv run docs/generate.py")


if __name__ == "__main__":
    unittest.main()
