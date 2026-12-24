"""Os 30 problemas de lógica, com uma solução montada com as peças do kit.

Uso: uv run blocks/problems.py

Gera problems.pdf (para os alunos) e gabarito.pdf (gabarito do professor). Cada
solução é executada pelos testes, que conferem a saída e se o kit tem todas as
peças necessárias.
"""

from dataclasses import dataclass

import pdf  # isort: skip - deixa o pacote `core` importável para o assembly
import assembly
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


@dataclass(frozen=True)
class Problema:
    titulo: str
    enunciado: str
    solucao: str  # uma linha por peça de comando, sem o início e o fim
    saida: str
    # Preenchido quando o aluno escolhe os valores: diz o que o gabarito usou
    escolha: str = ""

    @property
    def linhas(self):
        miolo = [l.strip() for l in self.solucao.strip().splitlines()]
        return ["inicio", *miolo, "fim"]


@dataclass(frozen=True)
class Nivel:
    nome: str
    descricao: str
    cor: str  # chave de pdf.CORES
    problemas: list


NIVEIS = [
    Nivel(
        "Contas e variáveis",
        "Guarde valores com FAÇA e mostre o resultado com DIGA.",
        "atribuir",
        [
            Problema(
                "Os lápis de Davi",
                "Davi tem alguns lápis, e você escolhe quantos. Faça um programa "
                "que guarde essa quantidade e mostre quantos lápis Davi tem.",
                """
                quantidade vale 5
                mostre quantidade
                """,
                "5",
                "5 lápis",
            ),
            Problema(
                "Cesta de frutas",
                "Gabriel tem 3 laranjas e 8 bananas. Faça um programa que some as "
                "frutas e mostre quantas ele tem no total.",
                """
                valor1 vale 3
                valor2 vale 8
                resultado vale valor1 + valor2
                mostre resultado
                """,
                "11",
            ),
            Problema(
                "As balas de Arthur",
                "Arthur tinha 10 balas e comeu 3. Faça um programa que calcule e "
                "mostre quantas balas sobraram.",
                """
                quantidade vale 10
                resultado vale quantidade - 3
                mostre resultado
                """,
                "7",
            ),
            Problema(
                "Carrinhos vermelhos",
                "Mariana tem 12 carrinhos, e 4 deles são vermelhos. Faça um "
                "programa que mostre quantos carrinhos não são vermelhos.",
                """
                mostre 12 - 4
                """,
                "8",
            ),
            Problema(
                "Pacotes de figurinhas",
                "Cada pacote de figurinhas custa 2 reais. Faça um programa que "
                "mostre quantos reais Nicolly gastará se comprar 5 pacotes.",
                """
                quantidade vale 5
                resultado vale quantidade * 2
                mostre resultado
                """,
                "10",
            ),
            Problema(
                "Bombons entre amigos",
                "Bernardo tem 8 bombons e quer dividi-los igualmente entre ele e "
                "três amigos. Faça um programa que mostre quantos bombons cada "
                "um vai receber.",
                """
                amigos vale 3 + 1
                resultado vale 8 / amigos
                mostre resultado
                """,
                "2",
            ),
            Problema(
                "As balas que sobram",
                "Thiago vai distribuir 7 balas igualmente entre 3 amigos, dando a "
                "cada um o máximo possível de balas inteiras. Faça um programa que "
                "mostre quantas balas sobram.",
                """
                resto vale 7 % 3
                mostre resto
                """,
                "1",
            ),
            Problema(
                "Treino de corrida",
                "Guilherme corre 3 km por dia. Faça um programa que calcule em "
                "quantos dias ele completará 18 km.",
                """
                resultado vale 18 / 3
                mostre resultado
                """,
                "6",
            ),
            Problema(
                "Vans do passeio",
                "Uma turma de 20 alunos vai a um passeio, e em cada van cabem 6. "
                "Faça um programa que mostre quantas vans ficam cheias e, depois, "
                "quantos alunos sobram para a última van.",
                """
                mostre 20 // 6
                mostre 20 % 6
                """,
                "3\n2",
            ),
            Problema(
                "Pontos no jogo",
                "Em um jogo, cada acerto vale 10 pontos e cada erro tira 5. Mel "
                "acertou 4 vezes e errou 2. Faça um programa que calcule e mostre "
                "a pontuação final dela.",
                """
                valor1 vale 10 * 4
                valor2 vale 5 * 2
                mostre valor1 - valor2
                """,
                "30",
            ),
            Problema(
                "Troco da cantina",
                "Lia comprou 3 sucos de 4 reais cada e pagou com uma nota de 20 "
                "reais. Faça um programa que mostre quanto ela recebeu de troco.",
                """
                valor vale 3 * 4
                resultado vale 20 - valor
                mostre resultado
                """,
                "8",
            ),
            Problema(
                "Cerca da horta",
                "A horta da escola é um retângulo de 6 metros por 4 metros. Faça "
                "um programa que mostre quantos metros de cerca são necessários "
                "para dar uma volta completa nela.",
                """
                valor vale 6 + 4
                resultado vale valor * 2
                mostre resultado
                """,
                "20",
            ),
        ],
    ),
    Nivel(
        "Decisões",
        "Use SE, SENÃO SE e SENÃO para o programa escolher o que fazer.",
        "condicao",
        [
            Problema(
                "Nota de matemática",
                "Escolha a nota de Gabriella, de 0 a 10. Faça um programa que "
                "mostre 1 se a nota for maior ou igual a 6 e mostre 0 se for "
                "menor que 6.",
                """
                valor vale 7
                se valor >= 6
                mostre 1
                senao
                mostre 0
                fim se
                """,
                "1",
                "nota 7",
            ),
            Problema(
                "O maior número",
                "Duda e Giovanna escolheram dois números diferentes. Faça um "
                "programa que mostre qual deles é o maior.",
                """
                valor1 vale 9
                valor2 vale 14
                se valor1 > valor2
                mostre valor1
                senao
                mostre valor2
                fim se
                """,
                "14",
                "9 e 14",
            ),
            Problema(
                "Par ou ímpar?",
                "Escolha um número. Faça um programa que mostre VERDADEIRO se ele "
                "for par e FALSO se for ímpar.",
                """
                valor vale 15
                resto vale valor % 2
                se resto == 0
                mostre verdadeiro
                senao
                mostre falso
                fim se
                """,
                "FALSO",
                "o número 15",
            ),
            Problema(
                "Montanha-russa",
                "Só entra na montanha-russa quem tem 12 anos ou mais. Escolha a "
                "idade de uma pessoa e faça um programa que mostre VERDADEIRO se "
                "ela pode entrar e FALSO se não pode.",
                """
                valor vale 12
                se valor < 12
                mostre falso
                senao
                mostre verdadeiro
                fim se
                """,
                "VERDADEIRO",
                "12 anos",
            ),
            Problema(
                "Que roupa vestir?",
                "Escolha a temperatura do dia. Faça um programa que mostre 1 "
                "(casaco) se ela for menor que 10 graus, 2 (blusa) se for de 10 a "
                "19 graus e 3 (camiseta) se for de 20 graus ou mais.",
                """
                valor vale 16
                se valor < 10
                mostre 1
                senao se valor < 20
                mostre 2
                senao
                mostre 3
                fim se
                """,
                "2",
                "16 graus",
            ),
            Problema(
                "Desconto na livraria",
                "Cada gibi custa 5 reais. Quem compra 3 gibis ou mais ganha 2 "
                "reais de desconto no total. Escolha quantos gibis comprar e faça "
                "um programa que mostre o valor a pagar.",
                """
                quantidade vale 4
                resultado vale quantidade * 5
                se quantidade >= 3
                resultado vale resultado - 2
                fim se
                mostre resultado
                """,
                "18",
                "4 gibis",
            ),
            Problema(
                "Jogo da memória",
                "No jogo da memória, duas cartas formam um par quando têm o mesmo "
                "número. Escolha os números das duas cartas e faça um programa que "
                "mostre 1 se elas formam um par e 0 se não formam.",
                """
                valor1 vale 8
                valor2 vale 8
                se valor1 == valor2
                mostre 1
                senao
                mostre 0
                fim se
                """,
                "1",
                "8 e 8",
            ),
        ],
    ),
    Nivel(
        "Repetições",
        "Use REPITA quando souber quantas vezes algo deve acontecer.",
        "laco",
        [
            Problema(
                "Eco",
                "Escolha um número. Faça um programa que mostre esse mesmo número "
                "3 vezes, uma embaixo da outra.",
                """
                repita 3
                mostre 7
                fim repita
                """,
                "7\n7\n7",
                "o número 7",
            ),
            Problema(
                "Contando até 10",
                "Faça um programa que mostre os números de 1 a 10, em ordem.",
                """
                valor vale 1
                repita 10
                mostre valor
                valor vale valor + 1
                fim repita
                """,
                "\n".join(str(n) for n in range(1, 11)),
            ),
            Problema(
                "Lançamento do foguete",
                "O foguete vai decolar! Faça um programa que mostre a contagem "
                "regressiva de 5 até 0.",
                """
                valor vale 5
                repita 6
                mostre valor
                valor vale valor - 1
                fim repita
                """,
                "5\n4\n3\n2\n1\n0",
            ),
            Problema(
                "Tabuada do 3",
                "Maria Alice está aprendendo a multiplicar. Faça um programa que "
                "mostre os 4 primeiros resultados da tabuada do 3, começando do 0.",
                """
                resultado vale 0
                repita 4
                mostre resultado
                resultado vale resultado + 3
                fim repita
                """,
                "0\n3\n6\n9",
            ),
            Problema(
                "Cofrinho",
                "Caio tem 5 reais no cofrinho e guarda mais 2 reais por dia. Faça "
                "um programa que mostre quantos reais ele terá depois de 6 dias.",
                """
                valor vale 5
                repita 6
                valor vale valor + 2
                fim repita
                mostre valor
                """,
                "17",
            ),
            Problema(
                "Plantas no lago",
                "Um lago tem 1 planta, e a quantidade dobra a cada dia. Faça um "
                "programa que mostre quantas plantas há no fim de cada um dos 4 "
                "primeiros dias.",
                """
                quantidade vale 1
                repita 4
                quantidade vale quantidade * 2
                mostre quantidade
                fim repita
                """,
                "2\n4\n8\n16",
            ),
            Problema(
                "Pilha de caixas",
                "Uma pilha tem 1 caixa no topo, 2 na fileira de baixo, 3 na "
                "seguinte e assim por diante, até a fileira com 5. Faça um "
                "programa que some todas e mostre o total de caixas.",
                """
                resultado vale 0
                valor vale 1
                repita 5
                resultado vale resultado + valor
                valor vale valor + 1
                fim repita
                mostre resultado
                """,
                "15",
            ),
        ],
    ),
    Nivel(
        "Desafios",
        "Junte ENQUANTO e SE no mesmo programa.",
        "operador",
        [
            Problema(
                "Páginas pares",
                "Rezende vai estudar um livro lendo só as páginas de número par, "
                "começando na página 2. Escolha até que página ele deve ler e faça "
                "um programa que mostre as páginas que ele lerá.",
                """
                valor vale 2
                enquanto valor <= 10
                mostre valor
                valor vale valor + 2
                fim enquanto
                """,
                "2\n4\n6\n8\n10",
                "leitura até a página 10",
            ),
            Problema(
                "O lado direito da rua",
                "Uma rua tem 10 casas, numeradas de 1 a 10. As de número par ficam "
                "do lado esquerdo e as de número ímpar, do lado direito. Faça um "
                "programa que mostre os números das casas do lado direito.",
                """
                valor vale 1
                enquanto valor <= 10
                resto vale valor % 2
                se resto != 0
                mostre valor
                fim se
                valor vale valor + 1
                fim enquanto
                """,
                "1\n3\n5\n7\n9",
            ),
            Problema(
                "Múltiplos de 5",
                "Faça um programa que passe por todos os números de 0 a 20 e "
                "mostre só os múltiplos de 5. Dica: o resto da divisão de um "
                "múltiplo de 5 por 5 é sempre 0.",
                """
                valor vale 0
                enquanto valor <= 20
                resto vale valor % 5
                se resto == 0
                mostre valor
                fim se
                valor vale valor + 1
                fim enquanto
                """,
                "0\n5\n10\n15\n20",
            ),
            Problema(
                "Menos o 7!",
                "Reginaldo gosta de contar de 0 a 10, mas sempre pula o 7. Faça um "
                "programa que mostre todos os números que ele conta.",
                """
                valor vale 0
                enquanto valor <= 10
                se valor != 7
                mostre valor
                fim se
                valor vale valor + 1
                fim enquanto
                """,
                "\n".join(str(n) for n in range(11) if n != 7),
            ),
        ],
    ),
]

PROBLEMAS = [problema for nivel in NIVEIS for problema in nivel.problemas]


# --------------------------------------------------------------------------
# PDFs
# --------------------------------------------------------------------------

LARGURA, ALTURA = (lado / mm for lado in A4)
MARGEM = 14
TEXTO = "Lexend"
CINZA = HexColor("#5B6470")

# Cada nível é desenhado como um laço: o braço da peça abraça os problemas
BRACO = 7
TOPO_NIVEL = 30
TOPO_CONTINUACAO = 18
CORPO = 4.3  # tamanho da letra dos enunciados
ENTRELINHA = 6.4


def _registrar_fontes():
    pdf.registrar_fonte()
    arquivo = pdf.PASTA / "fonts" / "Lexend-400.ttf"
    pdfmetrics.registerFont(TTFont(TEXTO, str(arquivo)))


def _escrever(canvas, x, y, texto, fonte, tamanho, cor=pdf.PRETO):
    canvas.setFont(fonte, tamanho)
    canvas.setFillColor(cor)
    canvas.drawString(x, ALTURA - y, texto)


def _forma(canvas, contorno, x, y, cor):
    canvas.setFillColor(cor)
    canvas.setStrokeColor(cor)
    canvas.setLineWidth(0.1)
    pdf.tracar(canvas, contorno, x, ALTURA - y)


def _cabecalho(canvas, titulo, subtitulo):
    """Título da primeira página, com o formato da peça "INÍCIO"."""
    largura = LARGURA - 2 * MARGEM
    contorno = [
        (0, 0, 14),
        (largura, 0, 14),
        (largura, 40, 3),
        *pdf.recorte(11, 40, invertido=True),
        (0, 40, 3),
    ]
    _forma(canvas, contorno, MARGEM, MARGEM, pdf.CORES["algoritmo"])
    _escrever(canvas, MARGEM + 12, MARGEM + 19, titulo, pdf.FONTE, 9.5, white)
    _escrever(canvas, MARGEM + 12, MARGEM + 29, subtitulo, TEXTO, 4.6, white)
    return MARGEM + 40


def _abrir_nivel(canvas, y, nivel, fim, continua):
    """
    Desenha o bloco do nível com o braço descendo até `fim`. Em `continua`, é a
    sequência de um nível que começou na página anterior.
    """
    cor = pdf.CORES[nivel.cor]
    largura = LARGURA - 2 * MARGEM
    topo = TOPO_CONTINUACAO if continua else TOPO_NIVEL
    altura = fim - y
    contorno = [
        (0, 0, 3),
        *pdf.recorte(11, 0),
        (largura, 0, 3),
        (largura, topo, 3),
        *pdf.recorte(11 + BRACO, topo, invertido=True),
        (BRACO, topo, 2),
        (BRACO, altura - 7, 2),
        (70, altura - 7, 2),
        (70, altura, 2),
        (0, altura, 3),
    ]
    _forma(canvas, contorno, MARGEM, y, cor)
    tinta = pdf.cor_do_texto(cor)
    if continua:
        nome = f"{nivel.nome} (continuação)"
        _escrever(canvas, MARGEM + 30, y + 11.5, nome, pdf.FONTE, 6, tinta)
    else:
        _escrever(canvas, MARGEM + 30, y + 13, nivel.nome, pdf.FONTE, 8, tinta)
        _escrever(canvas, MARGEM + 30, y + 22, nivel.descricao, TEXTO, 4.3, tinta)
    return y + topo


def gerar_problemas(destino=pdf.PASTA / "problems.pdf"):
    _registrar_fontes()
    canvas = Canvas(str(destino), pagesize=A4, invariant=1)
    canvas.setTitle("Algoritmo Físico: 30 problemas de lógica")
    x_numero = MARGEM + BRACO + 6
    x_texto = x_numero + 18
    largura_texto = LARGURA - MARGEM - x_texto - 2
    limite = ALTURA - MARGEM - 3

    # Primeiro decide o que vai em cada página; só depois desenha
    paginas = []
    numero = 0
    for nivel in NIVEIS:
        pagina = (nivel, False, [])
        y = MARGEM + (0 if paginas else 40) + TOPO_NIVEL + 13
        for problema in nivel.problemas:
            numero += 1
            linhas = simpleSplit(problema.enunciado, TEXTO, CORPO, largura_texto)
            altura = 8 + len(linhas) * ENTRELINHA + 6
            if y + altura > limite - 7:
                paginas.append(pagina)
                pagina = (nivel, True, [])
                y = MARGEM + TOPO_CONTINUACAO + 13
            pagina[2].append((numero, problema, linhas, altura))
            y += altura
        paginas.append(pagina)

    for indice, (nivel, continua, itens) in enumerate(paginas, 1):
        canvas.scale(mm, mm)
        y = MARGEM
        if indice == 1:
            y = _cabecalho(
                canvas,
                "30 problemas de lógica",
                "Monte cada programa com os blocos, tire uma foto e veja se funcionou.",
            )
        # O espaço que sobra é repartido entre os problemas
        topo = TOPO_CONTINUACAO if continua else TOPO_NIVEL
        ocupado = y + topo + 13 + sum(item[3] for item in itens) + 7
        folga = min((limite - ocupado) / len(itens), 7)
        fim = ocupado + folga * len(itens)
        y = _abrir_nivel(canvas, y, nivel, fim, continua) + 13
        cor = pdf.CORES[nivel.cor]
        for numero, problema, linhas, altura in itens:
            canvas.setFillColor(cor)
            canvas.roundRect(x_numero, ALTURA - y - 7, 13, 13, 2.5, stroke=0, fill=1)
            canvas.setFillColor(pdf.cor_do_texto(cor))
            canvas.setFont(pdf.FONTE, 6.5)
            canvas.drawCentredString(x_numero + 6.5, ALTURA - y - 2.9, str(numero))
            _escrever(canvas, x_texto, y, problema.titulo, pdf.FONTE, 5.4)
            for i, linha in enumerate(linhas):
                _escrever(canvas, x_texto, y + 8 + i * ENTRELINHA, linha, TEXTO, CORPO)
            y += altura + folga
        rodape = f"Página {indice} de {len(paginas)}"
        _escrever(canvas, MARGEM, ALTURA - 8, rodape, TEXTO, 3.2, CINZA)
        canvas.showPage()
    canvas.save()


def gerar_gabarito(destino=pdf.PASTA / "gabarito.pdf"):
    _registrar_fontes()
    canvas = Canvas(str(destino), pagesize=A4, invariant=1)
    canvas.setTitle("Algoritmo Físico: gabarito dos problemas")
    escala = 0.3
    vao = 6
    margem = 10
    coluna = (LARGURA - 2 * margem - vao) / 2

    canvas.scale(mm, mm)
    _escrever(canvas, margem, 20, "Gabarito do professor", pdf.FONTE, 8)
    aviso = (
        "Uma solução possível para cada problema. Outros programas também estão "
        "certos se mostrarem a mesma saída."
    )
    for i, linha in enumerate(simpleSplit(aviso, TEXTO, 3.8, LARGURA - 2 * margem)):
        _escrever(canvas, margem, 27 + i * 5.2, linha, TEXTO, 3.8, CINZA)

    # Uma pilha por coluna: a próxima solução vai para a coluna mais curta
    alturas = [44, 44]
    for numero, problema in enumerate(PROBLEMAS, 1):
        montagem, _, altura = assembly.montar(problema.linhas)
        saida = "Saída: " + ", ".join(problema.saida.split("\n"))
        if problema.escolha:
            saida += f" (com {problema.escolha})"
        notas = simpleSplit(saida, TEXTO, 3.5, coluna)
        texto = 6 + len(notas) * 4.8
        total = texto + altura * escala + 11
        lado = 0 if alturas[0] <= alturas[1] else 1
        if alturas[lado] + total > ALTURA - 5:
            canvas.showPage()
            canvas.scale(mm, mm)
            alturas = [16, 16]
            lado = 0
        x = margem + lado * (coluna + vao)
        y = alturas[lado]
        _escrever(canvas, x, y, f"{numero}. {problema.titulo}", pdf.FONTE, 4.4)
        for i, linha in enumerate(notas):
            _escrever(canvas, x, y + 5.4 + i * 4.8, linha, TEXTO, 3.5, CINZA)
        canvas.saveState()
        canvas.translate(x, ALTURA - y - texto)
        canvas.scale(escala, escala)
        assembly.desenhar(canvas, montagem, 0, 0)
        canvas.restoreState()
        alturas[lado] += total
    canvas.save()


if __name__ == "__main__":
    gerar_problemas()
    gerar_gabarito()
