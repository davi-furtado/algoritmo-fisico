import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "blocks"))

import pdf
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


class TestKit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pdfmetrics.registerFont(TTFont(pdf.FONTE, str(pdf.FONTE_TTF)))
        cls.kit = pdf.criar_kit()

    def test_kit_tem_todos_os_blocos(self):
        blocos = json.loads((ROOT / "blocks/blocks.json").read_text())
        impressos = {
            item[4]
            for grupo in self.kit
            for peca in grupo
            for item in peca.itens
            if item[0] == "marcador"
        }
        self.assertEqual(impressos, set(blocos.values()))

    def test_todas_as_pecas_cabem_na_folha(self):
        for grupo in self.kit:
            paginas = pdf.distribuir(grupo)
            self.assertEqual(sum(map(len, paginas)), len(grupo))
            for peca, x, y in (item for pagina in paginas for item in pagina):
                self.assertLessEqual(x + peca.largura, pdf.LARGURA_PAGINA - pdf.MARGEM)
                self.assertLessEqual(
                    y + peca.altura + peca.abaixo, pdf.ALTURA_PAGINA - pdf.MARGEM
                )


if __name__ == "__main__":
    unittest.main()
