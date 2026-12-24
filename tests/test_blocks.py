import contextlib
import io
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "blocks"))

import assembly
import pdf
import problems

from core import converter, interpreter


class TestKit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pdf.registrar_fonte()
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

    def test_nenhuma_folha_fica_quase_vazia(self):
        for grupo in self.kit:
            for pagina in pdf.distribuir(grupo):
                fundo = max(y + peca.altura for peca, _, y in pagina)
                self.assertGreater(fundo, 0.7 * pdf.ALTURA_PAGINA)

    def test_marcadores_nao_repetem_os_do_kit_antigo(self):
        atuais = json.loads((ROOT / "blocks/blocks.json").read_text())
        antigos = json.loads((ROOT / "tests/blocks_kit_antigo.json").read_text())
        self.assertFalse(set(atuais) & set(antigos))
        self.assertEqual(set(atuais.values()), set(antigos.values()))


class TestProblemas(unittest.TestCase):
    def test_sao_30_com_titulos_diferentes(self):
        self.assertEqual(len({p.titulo for p in problems.PROBLEMAS}), 30)

    def test_solucao_mostra_a_saida_esperada(self):
        for problema in problems.PROBLEMAS:
            with self.subTest(problema.titulo):
                texto = "\n".join(problema.linhas)
                saida = interpreter.execute(converter.clean(texto))
                self.assertEqual(saida, (problema.saida, None))

    def test_python_da_solucao_mostra_o_mesmo(self):
        for problema in problems.PROBLEMAS:
            with self.subTest(problema.titulo):
                python = converter.to_python("\n".join(problema.linhas))
                tela = io.StringIO()
                with contextlib.redirect_stdout(tela):
                    exec(python, {})  # noqa: S102
                # O Python escreve 2.0 e True onde os blocos mostram 2 e VERDADEIRO
                obtido = tela.getvalue().strip().replace(".0", "")
                obtido = obtido.replace("True", "VERDADEIRO").replace("False", "FALSO")
                self.assertEqual(obtido, problema.saida)

    def test_um_kit_basta_para_montar_cada_solucao(self):
        kit = Counter({**pdf.COMANDOS, **pdf.ENCAIXAVEIS})
        for problema in problems.PROBLEMAS:
            with self.subTest(problema.titulo):
                usadas = Counter()
                for linha in problema.linhas:
                    comando, espacos, blocos = assembly.separar(linha)
                    usadas[comando, espacos] += 1
                    usadas.update(blocos)
                self.assertFalse(usadas - kit)


if __name__ == "__main__":
    unittest.main()
