import ast
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "blocks"), str(ROOT / "tests")]

import cv2
import problems
from core_multiple import KIT_ANTIGO, ler

from core import converter, interpreter, pipeline, reader
from core.errors import ERROS, EXEMPLO_ESPACO, EXEMPLO_FECHADOR, ErroDeAlgoritmo


def rodar(*linhas):
    """Devolve (saida, erro, python) do algoritmo entre "inicio" e "fim"."""
    texto = converter.clean("\n".join(["inicio", *linhas, "fim"]))
    saida, erro = interpreter.execute(texto)
    explicacao = f"{erro.titulo}. {erro.conserto}" if erro else None
    return saida, explicacao, converter.to_python(texto)


def erro_de(*linhas):
    """Devolve (código do erro, linha apontada), contando do "inicio" = 0."""
    texto = converter.clean("\n".join(["inicio", *linhas]))
    erro = interpreter.execute(texto)[1]
    return erro and (erro.codigo, erro.linha)


class TestFotos(unittest.TestCase):
    def test_fotos_de_exemplo(self):
        esperados = json.loads((ROOT / "tests" / "results.json").read_text("utf-8"))
        fotos = {
            f.relative_to(ROOT).as_posix() for f in (ROOT / "pics").rglob("*.jpeg")
        }
        self.assertEqual({e["path"] for e in esperados}, fotos)
        for esperado in esperados:
            with self.subTest(esperado["path"]):
                self.assertEqual(ler(esperado["path"]), esperado)

    def test_foto_de_cada_problema_da_a_resposta_do_gabarito(self):
        for numero, problema in enumerate(problems.PROBLEMAS, 1):
            with self.subTest(problema.titulo):
                (foto,) = (ROOT / "pics").glob(f"{numero:02}-*.jpeg")
                resultado = pipeline.process_file(foto)
                self.assertEqual(resultado["output"], problema.saida)
                self.assertIsNone(resultado["error"])

    def test_foto_do_kit_antigo_avisa_em_vez_de_ler_errado(self):
        resultado = pipeline.process_file(ROOT / "pics" / "old" / "Img-1.jpeg")
        self.assertIn("kit antigo", resultado["error"])
        self.assertEqual(resultado["pseudocode"], "")


class TestLeitura(unittest.TestCase):
    def linhas(self, *blocos):
        ids = {texto: int(numero) for numero, texto in reader.BLOCOS.items()}
        pontos = [(x, y, ids[texto]) for x, y, texto in blocos]
        return [
            [reader.BLOCOS[str(m)] for _, m in sorted(linha["itens"])]
            for linha in reader._agrupar_linhas(pontos, tamanho=1)
        ]

    def test_fechadores_empilhados_ficam_em_linhas_separadas(self):
        # Distâncias medidas em pics/old/img-24.jpeg, em tamanhos de marcador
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
        for nome, esperado in (("134_divisao_inteira", "//"), ("135_resto", "%")):
            imagem = cv2.imread(str(ROOT / f"blocks/arucos/{nome}.png"))
            self.assertEqual(reader.read_blocks(imagem), esperado)


class TestFechadores(unittest.TestCase):
    """Cada "fim" fecha só o seu próprio bloco."""

    ABERTURAS = ("se", "repita", "enquanto")

    def test_fechador_certo(self):
        for abertura in self.ABERTURAS:
            with self.subTest(abertura):
                condicao = "1" if abertura != "enquanto" else "falso"
                _, erro, _ = rodar(f"{abertura} {condicao}", f"fim {abertura}")
                self.assertIsNone(erro)

    def test_fechador_trocado_da_erro(self):
        for abertura in self.ABERTURAS:
            for outro in self.ABERTURAS:
                if outro == abertura:
                    continue
                with self.subTest(abertura=abertura, fechador=outro):
                    saida, erro, _ = rodar(f"{abertura} 1", "mostre 9", f"fim {outro}")
                    self.assertEqual(saida, "")
                    self.assertIn(f'Troque "FIM {outro.upper()}"', erro)
                    self.assertIn(f'por "FIM {abertura.upper()}"', erro)

    def test_fim_simples_nao_fecha_outros_blocos(self):
        for abertura in self.ABERTURAS:
            with self.subTest(abertura):
                saida, erro, _ = rodar(f"{abertura} 1", "mostre 9")
                self.assertEqual(saida, "")
                self.assertIn(f'Faltou o bloco "FIM {abertura.upper()}"', erro)

    def test_fechador_sobrando_da_erro(self):
        saida, erro, _ = rodar("mostre 9", "fim enquanto")
        self.assertEqual(saida, "")
        self.assertIn('Sobrou o bloco "FIM ENQUANTO"', erro)

    def test_python_nao_aparece_se_o_fechador_estiver_errado(self):
        # Img-10 tem um "REPITA" sem "FIM REPITA"
        resultado = pipeline.process_file(
            ROOT / "pics" / "old" / "Img-10.jpeg", KIT_ANTIGO
        )
        self.assertIn('Faltou o bloco "FIM REPITA"', resultado["error"])
        self.assertEqual(resultado["python"], "")


class TestExplicacoes(unittest.TestCase):
    """O erro certo, na linha certa, com um exemplo que funciona."""

    CASOS = (
        ("falta_fim", None, ["mostre 9"]),
        ("falta_fechador", 1, ["repita 3", "mostre 9", "fim"]),
        ("falta_fechador", 1, ["repita 3", "mostre 9"]),
        # O "fim repita" está certo: quem falta é o "fim se" de dentro
        ("falta_fechador", 2, ["repita 3", "se 1", "mostre 9", "fim repita", "fim"]),
        ("fechador_trocado", 3, ["repita 3", "mostre 9", "fim enquanto", "fim"]),
        ("fechador_sobrando", 2, ["mostre 9", "fim se", "fim"]),
        ("senao_sem_se", 2, ["repita 3", "senao", "fim repita", "fim"]),
        ("depois_do_senao", 3, ["se 1", "senao", "senao", "fim se", "fim"]),
        ("depois_do_senao", 3, ["se 1", "senao", "senao se 1", "fim se", "fim"]),
        ("falta_variavel", 1, ["vale 3", "fim"]),
        ("variavel_errada", 1, ["3 vale 5", "fim"]),
        ("variavel_errada", 1, ["mostre valor vale 5", "fim"]),
        ("espaco_vazio", 1, ["mostre", "fim"]),
        ("espaco_vazio", 1, ["valor vale", "fim"]),
        ("espaco_vazio", 1, ["enquanto", "fim enquanto", "fim"]),
        ("espaco_vazio", 2, ["se 0", "senao se", "fim se", "fim"]),
        ("conta_incompleta", 1, ["mostre + 3", "fim"]),
        ("conta_incompleta", 1, ["mostre 3 +", "fim"]),
        ("conta_incompleta", 1, ["mostre 3 + * 2", "fim"]),
        ("falta_sinal", 1, ["mostre 3 2", "fim"]),
        ("bloco_sobrando", 1, ["mostre 3 mostre 2", "fim"]),
        ("variavel_sem_valor", 1, ["mostre valor", "fim"]),
        ("divisao_por_zero", 1, ["mostre 8 % 0", "fim"]),
        ("vezes_quebradas", 1, ["repita 7 / 2", "fim repita", "fim"]),
    )

    def test_cada_erro_aponta_a_sua_linha(self):
        for codigo, linha, linhas in self.CASOS:
            with self.subTest(linhas):
                self.assertEqual(erro_de(*linhas), (codigo, linha))

    def test_laco_infinito_aponta_o_laco_que_nao_para(self):
        dentro = ["enquanto 1", "repita 20", "valor vale 1", "fim repita"]
        self.assertEqual(erro_de(*dentro, "fim enquanto", "fim"), ("laco_infinito", 1))
        fora = ["repita 20", "enquanto 1", "valor vale 1", "fim enquanto"]
        self.assertEqual(erro_de(*fora, "fim repita", "fim"), ("laco_infinito", 2))
        muitos = [*["repita 20 * 20"] * 3, "valor vale 1", *["fim repita"] * 3]
        self.assertEqual(erro_de(*muitos, "fim")[0], "voltas_demais")

    def test_exemplos_funcionam(self):
        exemplos = {erro.exemplo for erro in ERROS.values() if "{" not in erro.exemplo}
        exemplos |= {*EXEMPLO_ESPACO.values(), *EXEMPLO_FECHADOR.values()}
        exemplos.add(
            ErroDeAlgoritmo("variavel_sem_valor", bloco="", variavel="resto").exemplo
        )
        for exemplo in filter(None, exemplos):
            with self.subTest(exemplo):
                saida, erro = interpreter.execute(f"inicio\n{exemplo}\nfim")
                self.assertIsNone(erro)
                self.assertTrue(saida)

    def test_inicio_e_fim_sao_obrigatorios(self):
        for texto, codigo, tela in (
            ("mostre 9\nfim", "falta_inicio", "DIGA 9\nFIM"),
            ("inicio\nmostre 9", "falta_fim", "INÍCIO\n  DIGA 9"),
            ("mostre 9", "falta_inicio", "DIGA 9"),
        ):
            with (
                self.subTest(texto),
                mock.patch.object(reader, "read_blocks", return_value=texto),
            ):
                resultado = pipeline.process_image(None)
                self.assertEqual(resultado["error"], ERROS[codigo].titulo)
                self.assertEqual((resultado["output"], resultado["python"]), ("", ""))
                # A tela mostra só o que está na foto, sem completar a peça
                self.assertEqual(resultado["pseudocode"], tela)


class TestLinhaALinha(unittest.TestCase):
    def passos(self, *linhas):
        """Devolve [(linha contada de 1, texto)] de cada passo."""
        passos = interpreter.execute_steps("\n".join(["inicio", *linhas, "fim"]))[2]
        return [(passo["linha"] + 1, passo["texto"]) for passo in passos]

    def test_repeticao_volta_e_explica_a_conta(self):
        self.assertEqual(
            self.passos(
                "valor vale 1",
                "enquanto valor < 3",
                "valor vale valor + 1",
                "fim enquanto",
            ),
            [
                (1, "O algoritmo começa aqui."),
                (2, 'Guarda 1 em "VALOR".'),
                (3, "1 < 3 é VERDADEIRO, então começa a volta 1."),
                (4, 'Calcula 1 + 1, que dá 2, e guarda em "VALOR".'),
                (5, 'Fim da volta 1. Retorna para o "ENQUANTO".'),
                (3, "2 < 3 é VERDADEIRO, então começa a volta 2."),
                (4, 'Calcula 2 + 1, que dá 3, e guarda em "VALOR".'),
                (5, 'Fim da volta 2. Retorna para o "ENQUANTO".'),
                (3, "3 < 3 é FALSO, então sai da repetição."),
                (6, "O algoritmo termina aqui."),
            ],
        )

    def test_se_passa_so_pelas_linhas_executadas(self):
        linhas = (
            "se 1 > 2",
            "mostre 1",
            "senao se 1 > 3",
            "mostre 2",
            "senao",
            "mostre 3",
            "fim se",
        )
        visitadas = [linha for linha, _ in self.passos(*linhas)]
        self.assertEqual(visitadas, [1, 2, 4, 6, 7, 8, 9])

    def test_variaveis_de_cada_passo_nao_mudam_depois(self):
        passos = interpreter.execute_steps("inicio\nvalor vale 1\nvalor vale 2\nfim")[2]
        self.assertEqual(
            [passo["variaveis"] for passo in passos],
            [{}, {"VALOR": "1"}, {"VALOR": "2"}, {"VALOR": "2"}],
        )

    def test_passos_mostram_a_mesma_saida_e_cabem_no_limite(self):
        for problema in problems.PROBLEMAS:
            with self.subTest(problema.titulo):
                texto = "\n".join(problema.linhas)
                passos = interpreter.execute_steps(texto)[2]
                self.assertLess(len(passos), interpreter.LIMITE_PASSOS_GUARDADOS)
                saidas = [p["saida"] for p in passos if p["saida"] is not None]
                self.assertEqual("\n".join(saidas), problema.saida)

    def test_erro_na_execucao_e_o_ultimo_passo(self):
        self.assertEqual(
            self.passos("mostre 8 / 0")[-1], (2, "Não dá para dividir por zero.")
        )
        infinito = self.passos("enquanto 1", "mostre 1", "fim enquanto")
        self.assertEqual(len(infinito), interpreter.LIMITE_PASSOS_GUARDADOS + 1)
        self.assertIn("não parou de repetir", infinito[-1][1])

    def test_erro_de_montagem_nao_tem_passos(self):
        self.assertEqual(self.passos("repita 3"), [])

    def test_linha_em_python_e_a_mesma_do_pseudocodigo(self):
        texto = "inicio\nse 1 > 2\nsenao\nmostre 3\nfim se\nfim"
        with mock.patch.object(reader, "read_blocks", return_value=texto):
            resultado = pipeline.process_image(None)
        python = resultado["python"].split("\n")
        self.assertEqual(
            [
                (passo["line"], python[passo["python_line"] - 1].strip())
                for passo in resultado["steps"]
                if passo["python_line"]
            ],
            [(2, "if 1 > 2:"), (3, "else:"), (4, "print(3)")],
        )


class TestLinhaDoErro(unittest.TestCase):
    def processar(self, texto):
        with mock.patch.object(reader, "read_blocks", return_value=texto):
            return pipeline.process_image(None)

    def test_aponta_a_mesma_linha_no_python(self):
        resultado = self.processar(
            "inicio\nrepita 2\nmostre 1\nfim repita\nmostre 8 / 0\nfim"
        )
        self.assertEqual(resultado["help"]["line"], 5)
        linha = resultado["python"].split("\n")[resultado["help"]["python_line"] - 1]
        self.assertEqual(linha, "print(8 / 0)")

    def test_sem_python_nao_aponta_linha_nele(self):
        resultado = self.processar("inicio\nrepita 2\nmostre 1\nfim")
        self.assertEqual(resultado["python"], "")
        self.assertEqual(resultado["help"]["line"], 2)
        self.assertIsNone(resultado["help"]["python_line"])


class TestAchadosDaRevisao(unittest.TestCase):
    def processar(self, *linhas):
        texto = "\n".join(["inicio", *linhas, "fim"])
        with mock.patch.object(reader, "read_blocks", return_value=texto):
            return pipeline.process_image(None)

    def conferir_erro(self, linhas, titulo, linha):
        resultado = self.processar(*linhas)
        self.assertEqual(resultado["error"], titulo)
        self.assertEqual(resultado["help"]["line"], linha)
        self.assertEqual((resultado["output"], resultado["python"]), ("", ""))

    def test_senao_depois_do_fim_se(self):
        depois = ("se 9 > 5", "mostre 1", "fim se")
        titulo = 'O "SENÃO" está fora de um "SE"'
        self.conferir_erro((*depois, "senao", "mostre 0"), titulo, 5)
        self.conferir_erro(("senao", "mostre 0"), titulo, 2)
        self.conferir_erro(
            (*depois, "senao se 1 > 3", "mostre 2", "fim se"),
            'O "SENÃO SE" está fora de um "SE"',
            5,
        )

    def test_conta_errada_em_linha_que_nao_seria_executada(self):
        for linha, titulo in {
            "valor vale": 'Ficou um espaço vazio no bloco "VALER"',
            "mostre": 'Ficou um espaço vazio no bloco "DIGA"',
            "mostre 3 +": 'Falta um valor depois do sinal "+"',
            "mostre 3 2": 'Falta um sinal entre "3" e "2"',
        }.items():
            with self.subTest(linha):
                self.conferir_erro(
                    ("se 1 > 2", linha, "senao", "mostre 1", "fim se"), titulo, 3
                )

    def test_comando_com_marcador_nao_lido(self):
        for linha in ("valor 7", "valor > 5", "3 + 2"):
            with self.subTest(linha):
                self.conferir_erro(
                    (linha, "mostre 1"), f'Não entendi a linha "{linha.upper()}"', 2
                )

    def test_pecas_soltas_continuam_ignoradas(self):
        for linha in ("8", "- 3", "2 9", "resultado", ">= >="):
            with self.subTest(linha):
                resultado = self.processar(linha, "mostre 1")
                self.assertEqual((resultado["error"], resultado["output"]), (None, "1"))

    def test_repita_com_divisao_funciona_em_python(self):
        for linhas in (
            ("repita 8 / 4", "mostre 1", "fim repita"),
            (
                "valor vale 8 / 4",
                "resto vale valor + 1",
                "repita resto",
                "mostre 1",
                "fim repita",
            ),
        ):
            with self.subTest(linhas):
                resultado = self.processar(*linhas)
                tela = io.StringIO()
                with contextlib.redirect_stdout(tela):
                    exec(resultado["python"], {})  # noqa: S102
                self.assertEqual(tela.getvalue().strip(), resultado["output"])

    def test_repita_sem_divisao_fica_simples(self):
        python = self.processar("repita 3", "mostre 1", "fim repita")["python"]
        self.assertIn("range(3)", python)

    def test_comparacao_dupla_e_igual_em_python(self):
        resultado = self.processar("mostre 5 > 3 > 1 + 1")
        self.assertEqual(resultado["output"], "FALSO")
        self.assertEqual(resultado["python"], "print((5 > 3) > 1 + 1)")

    def test_textos_sem_ingles_e_com_virgula(self):
        passos = self.processar("repita verdadeiro", "mostre 1", "fim repita")["steps"]
        self.assertEqual(passos[1]["text"], "Começa a volta 1 de 1.")
        self.assertEqual(self.processar("mostre 10 / 3")["output"], "3,3333333333")
        self.assertEqual(self.processar("mostre 1000 / 10")["output"], "100")


class TestTextoDosBlocos(unittest.TestCase):
    """A tela mostra as palavras em caixa alta, como nas peças."""

    def test_pseudocodigo(self):
        texto = "inicio\nvalor vale 7 * 2\nrepita 3\nmostre valor\nfim repita\nfim"
        self.assertEqual(
            converter.indent_pseudocode(texto),
            "INÍCIO\n  FAÇA VALOR VALER 7 × 2\n  REPITA 3 VEZES\n"
            "    DIGA VALOR\n  FIM REPITA\nFIM",
        )

    def test_peca_que_falta_vira_espaco_vazio(self):
        self.assertIn(
            "FAÇA ___ VALER 7", converter.indent_pseudocode("inicio\nvale 7\nfim")
        )

    def test_saida_e_erros(self):
        self.assertEqual(rodar("mostre 3 == 3")[0], "VERDADEIRO")
        self.assertIn('"QUANTIDADE"', rodar("mostre quantidade")[1])


class TestAlgoritmos(unittest.TestCase):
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

    def test_blocos_soltos_sao_ignorados(self):
        saida, erro, python = rodar("mostre 9 senao se")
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
        self.assertIn("não parou de repetir", erro)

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
