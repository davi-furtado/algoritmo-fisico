import ast
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import cv2

from core import converter, interpreter, pipeline, reader


def rodar(*linhas):
    """Devolve (saida, erro, python) do algoritmo entre "inicio" e "fim"."""
    texto = converter.clean("\n".join(["inicio", *linhas, "fim"]))
    return *interpreter.execute(texto), converter.to_python(texto)


class TestFotos(unittest.TestCase):
    def test_fotos_de_exemplo(self):
        esperados = json.loads((ROOT / "tests" / "results.json").read_text())
        self.assertTrue(esperados)
        for esperado in esperados:
            with self.subTest(esperado["path"]):
                obtido = pipeline.process_file(ROOT / esperado["path"])
                self.assertEqual({"path": esperado["path"]} | obtido, esperado)

    def test_blocos_iguais_nos_dois_mapeamentos(self):
        impressos = json.loads((ROOT / "blocks/blocks.json").read_text())
        lidos = json.loads((ROOT / "core/blocks.json").read_text())
        self.assertEqual(impressos, lidos)


class TestLeitura(unittest.TestCase):
    def linhas(self, *blocos):
        ids = {texto: int(numero) for numero, texto in reader.BLOCOS.items()}
        pontos = [(x, y, ids[texto]) for x, y, texto in blocos]
        return [
            [reader.BLOCOS[str(m)] for _, m in sorted(linha["itens"])]
            for linha in reader._agrupar_linhas(pontos, tamanho=1)
        ]

    def test_fechadores_empilhados_ficam_em_linhas_separadas(self):
        # Distâncias medidas em pics/img-24.jpeg, em tamanhos de marcador
        self.assertEqual(
            self.linhas(
                (4.5, 18.5, "mostre"),
                (9.2, 18.0, "4"),
                (19.6, 20.1, "fim enquanto"),
                (19.2, 21.6, "fim"),
            ),
            [["mostre", "4"], ["fim enquanto"], ["fim"]],
        )

    def test_fim_ao_lado_do_comando_vem_depois_dele(self):
        self.assertEqual(
            self.linhas((4, 10, "mostre"), (9, 10, "4"), (20, 9.6, "fim")),
            [["mostre", "4", "fim"]],
        )

    def test_marcadores_dos_operadores(self):
        for nome, esperado in (("52_divisao_inteira", "//"), ("53_resto", "%")):
            imagem = cv2.imread(str(ROOT / f"blocks/arucos/{nome}.png"))
            self.assertEqual(reader.read_blocks(imagem), esperado)


class TestAlgoritmos(unittest.TestCase):
    def test_fechador_de_laco_trocado(self):
        saida, erro, python = rodar("repita 2", "mostre 9", "fim enquanto", "mostre 5")
        self.assertEqual((saida, erro), ("9\n9\n5", None))
        ast.parse(python)

    def test_laco_fechado_com_fim_se_da_erro(self):
        self.assertIn("fim repita", rodar("repita 2", "mostre 9", "fim se")[1])

    def test_resto_e_divisao_inteira(self):
        self.assertEqual(rodar("mostre 7 % 3", "mostre 7 // 3")[0], "1\n2")

    def test_senao_gera_python_valido(self):
        saida, erro, python = rodar(
            "valor vale 5",
            "se valor > 9",
            "mostre 1",
            "senao se valor > 4",
            "mostre 2",
            "senao",
            "mostre 3",
            "fim se",
        )
        self.assertEqual((saida, erro), ("2", None))
        ast.parse(python)
        self.assertIn("\nelif valor > 4:\n    print(2)\nelse:\n", python)

    def test_bloco_vazio_gera_pass(self):
        _, _, python = rodar("se 1 == 1", "fim se", "mostre 1")
        self.assertEqual(python, "if 1 == 1:\n    pass\nprint(1)")

    def test_fim_generico_fecha_so_o_bloco_de_dentro(self):
        self.assertEqual(rodar("repita 2", "mostre 9", "fim", "mostre 5")[0], "9\n9\n5")

    def test_ultimo_fim_fecha_tudo(self):
        self.assertEqual(rodar("repita 2", "repita 2", "mostre 9")[0], "9\n9\n9\n9")

    def test_blocos_soltos_sao_ignorados(self):
        saida, erro, python = rodar("mostre 9 senao se", "fim enquanto")
        self.assertEqual((saida, erro, python), ("9", None, "print(9)"))

    def test_numero_gigante_nao_trava(self):
        _, erro, _ = rodar(
            "valor vale 9",
            "enquanto verdadeiro",
            "valor vale valor * valor",
            "fim enquanto",
        )
        self.assertIn("grande demais", erro)

    def test_laco_infinito_para(self):
        _, erro, _ = rodar("enquanto verdadeiro", "mostre 1", "fim enquanto")
        self.assertIn("laço infinito", erro)

    def test_repita_aceita_resultado_de_divisao(self):
        self.assertEqual(rodar("repita 8 / 4", "mostre 1", "fim repita")[0], "1\n1")

    def test_reticencias_so_quando_a_saida_foi_cortada(self):
        # Os blocos vão até 20, então 200 sai de 10 * 20
        saida = rodar("repita 10 * 20", "mostre 1", "fim repita")[0]
        self.assertEqual(saida, "\n".join(["1"] * 200))
        saida = rodar("repita 11 * 20", "mostre 1", "fim repita")[0]
        self.assertTrue(saida.endswith("1\n..."))


if __name__ == "__main__":
    unittest.main()
