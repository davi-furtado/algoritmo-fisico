"""
Desenha blocks.pdf, com todas as peças prontas para imprimir e recortar.

Uso: uv run blocks/pdf.py

As medidas estão em milímetros, no tamanho real da peça impressa em A4. Para
mudar textos, cores ou quantidades, edite CORES, COMANDOS e ENCAIXAVEIS.
"""

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import imagecodecs
from PIL import Image
from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

# Permite importar o pacote `core` ao rodar o arquivo diretamente
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from generator import sanitize_filename

from core.labels import rotulo

PASTA = Path(__file__).resolve().parent
FONTE_TTF = PASTA.parent / "frontend" / "public" / "JetBrainsMonoNL-Bold.ttf"
FONTE = "JetBrainsMono"

LARGURA_PAGINA, ALTURA_PAGINA = (lado / mm for lado in landscape(A4))
MARGEM = 8
RODAPE = 4.5
ESPACO = 3  # entre as peças, para a tesoura passar

CORES = {
    "algoritmo": HexColor("#FF3B30"),  # início e fim
    "mostrar": HexColor("#FFC800"),
    "atribuir": HexColor("#16C253"),
    "condicao": HexColor("#1A73FF"),
    "laco": HexColor("#00C2D1"),
    "valor": HexColor("#FF8A00"),
    "variavel": HexColor("#FF4FA3"),
    "operador": HexColor("#A03DFF"),
}
PRETO = HexColor("#101418")

# Comandos
ALTURA = 34
ALTURA_FIM = 23
RAIO = 2.5
MARCADOR = 19
MARCADOR_FIM = 18
LETRA = 6
LETRA_FACA = 5  # o "FAÇA" com três espaços não comporta letras maiores

# Encaixe: o dente de baixo de uma peça entra no recorte de cima da seguinte
ENCAIXE_X = 11
ENCAIXE_TOPO = 14
ENCAIXE_FUNDO = 6.5
ENCAIXE_ALTURA = 4.5

# Braço que abraça os comandos de dentro de um "se" ou de um laço
BRACO = 6
BRACO_COMPRIMENTO = ALTURA / 2
RAIO_BRACO = 1

# Peças de encaixar nos espaços: valores são retangulares, operadores são ovais.
# São as mais fáceis de perder, por isso ocupam todo o tamanho possível: o
# "FAÇA" com três espaços já usa a largura inteira do A4.
ALTURA_VALOR = 20
LARGURA_VALOR = 58
LARGURA_OPERADOR = 36
MARCADOR_VALOR = 17
FOLGA = 0.5


@dataclass
class Peca:
    largura: float
    altura: float  # do corpo, sem braços nem encaixe
    cor: Color
    contorno: list  # vértices (x, y, raio), com y para baixo
    itens: list = field(default_factory=list)
    acima: float = 0  # quanto a peça passa do topo do corpo
    abaixo: float = 0  # quanto passa da base


# --------------------------------------------------------------------------
# Formatos
# --------------------------------------------------------------------------


def recorte(x, y, invertido=False):
    """Vértices do encaixe, da esquerda para a direita (ou o contrário)."""
    chanfro = (ENCAIXE_TOPO - ENCAIXE_FUNDO) / 2
    pontos = [
        (x, y, 0),
        (x + chanfro, y + ENCAIXE_ALTURA, 0.6),
        (x + chanfro + ENCAIXE_FUNDO, y + ENCAIXE_ALTURA, 0.6),
        (x + ENCAIXE_TOPO, y, 0),
    ]
    return pontos[::-1] if invertido else pontos


def _contorno(largura, altura, sobe=False, desce=False, ultimo=False):
    """Contorno de um comando; `sobe` e `desce` dizem onde ele tem braço."""
    pontos = []
    if sobe:
        pontos += [
            (0, -BRACO_COMPRIMENTO, RAIO_BRACO),
            (BRACO, -BRACO_COMPRIMENTO, RAIO_BRACO),
            (BRACO, 0, 0),
        ]
    else:
        pontos.append((0, 0, RAIO))
    pontos += recorte(ENCAIXE_X + BRACO * sobe, 0)
    pontos += [(largura, 0, RAIO), (largura, altura, RAIO)]
    if not ultimo:
        pontos += recorte(ENCAIXE_X + BRACO * desce, altura, invertido=True)
    if desce:
        pontos += [
            (BRACO, altura, 0),
            (BRACO, altura + BRACO_COMPRIMENTO, RAIO_BRACO),
            (0, altura + BRACO_COMPRIMENTO, RAIO_BRACO),
        ]
    else:
        pontos.append((0, altura, RAIO))
    return pontos


def _largura_texto(texto, tamanho):
    return pdfmetrics.stringWidth(texto, FONTE, tamanho)


def comando(cor, partes, sobe=False, desce=False, letra=LETRA):
    """
    Peça de comando. `partes` vai da esquerda para a direita: ("id", bloco),
    ("texto", rótulo), ("valor",) ou ("operador",).
    """
    x = 3
    itens = []
    for tipo, *dados in partes:
        if tipo == "id":
            itens.append(("marcador", x, ALTURA / 2, MARCADOR, dados[0]))
            x += MARCADOR
        elif tipo == "texto":
            itens.append(("texto", x, ALTURA / 2, letra, dados[0]))
            x += _largura_texto(dados[0], letra)
        else:
            largura = LARGURA_VALOR if tipo == "valor" else LARGURA_OPERADOR
            itens.append((f"espaco_{tipo}", x, ALTURA / 2, largura + 2 * FOLGA))
            x += largura + 2 * FOLGA
        x += 2
    largura = x + 1
    return Peca(
        largura,
        ALTURA,
        CORES[cor],
        _contorno(largura, ALTURA, sobe, desce),
        itens,
        acima=BRACO_COMPRIMENTO if sobe else 0,
        abaixo=BRACO_COMPRIMENTO if desce else ENCAIXE_ALTURA,
    )


def fechador(cor, bloco, texto):
    """Peças "fim": mais baixas que os comandos."""
    fecha_algoritmo = bloco == "fim"
    x = ENCAIXE_X + BRACO + ENCAIXE_TOPO + 1.5
    largura = 100
    return Peca(
        largura,
        ALTURA_FIM,
        CORES[cor],
        _contorno(
            largura, ALTURA_FIM, sobe=not fecha_algoritmo, ultimo=fecha_algoritmo
        ),
        [
            ("marcador", x, ALTURA_FIM / 2, MARCADOR_FIM, bloco),
            ("texto", x + MARCADOR_FIM + 2.5, ALTURA_FIM / 2, LETRA, texto),
        ],
        acima=0 if fecha_algoritmo else BRACO_COMPRIMENTO,
        abaixo=0 if fecha_algoritmo else ENCAIXE_ALTURA,
    )


def inicio():
    """Peça "início": topo arredondado, porque nada vem antes dela."""
    largura = 64
    contorno = [
        (0, 0, 11),
        (largura, 0, 11),
        (largura, ALTURA, RAIO),
        *recorte(ENCAIXE_X, ALTURA, invertido=True),
        (0, ALTURA, RAIO),
    ]
    itens = [
        ("marcador", 8, ALTURA / 2, MARCADOR, "inicio"),
        ("texto", 29.5, ALTURA / 2, 7.5, "INÍCIO"),
    ]
    return Peca(
        largura,
        ALTURA,
        CORES["algoritmo"],
        contorno,
        itens,
        abaixo=ENCAIXE_ALTURA,
    )


def encaixavel(bloco):
    """Valor, variável ou operador: vai dentro dos espaços dos comandos."""
    oval = bloco in OPERADORES
    cor = "operador" if oval else "variavel" if bloco in VARIAVEIS else "valor"
    texto = rotulo(bloco)
    largura = LARGURA_OPERADOR if oval else LARGURA_VALOR
    raio = ALTURA_VALOR / 2 if oval else RAIO
    tamanho = 5.8 if len(texto) > 2 else 7 if oval and len(texto) == 2 else 9
    x = 5 if oval else 1.5
    # Texto centralizado no espaço que sobra à direita do marcador
    inicio_texto = x + MARCADOR_VALOR
    fim = largura - (2 if oval else 0)
    centro = (inicio_texto + fim) / 2
    return Peca(
        largura,
        ALTURA_VALOR,
        CORES[cor],
        [
            (0, 0, raio),
            (largura, 0, raio),
            (largura, ALTURA_VALOR, raio),
            (0, ALTURA_VALOR, raio),
        ],
        [
            ("marcador", x, ALTURA_VALOR / 2, MARCADOR_VALOR, bloco),
            (
                "texto",
                centro - _largura_texto(texto, tamanho) / 2,
                ALTURA_VALOR / 2,
                tamanho,
                texto,
            ),
        ],
    )


def peca_de_comando(bloco, espacos=0):
    """
    Peça de um comando com 0, 1 (um valor) ou 3 espaços (valor, operador,
    valor). No "vale", conta só os espaços depois de "VALER".
    """
    vazios = [("valor",), ("operador",), ("valor",)][:espacos]
    nome = ("texto", rotulo(bloco))
    match bloco:
        case "inicio":
            return inicio()
        case "fim":
            return fechador("algoritmo", bloco, rotulo(bloco))
        case "fim se":
            return fechador("condicao", bloco, rotulo(bloco))
        case "fim repita" | "fim enquanto":
            return fechador("laco", bloco, rotulo(bloco))
        case "vale":
            partes = [("texto", "FAÇA"), ("valor",), ("id", bloco), nome, *vazios]
            return comando("atribuir", partes, letra=LETRA_FACA)
        case "mostre":
            return comando("mostrar", [("id", bloco), nome, *vazios])
        case "se":
            return comando("condicao", [("id", bloco), nome, *vazios], desce=True)
        case "senao" | "senao se":
            partes = [("id", bloco), nome, *vazios]
            return comando("condicao", partes, sobe=True, desce=True)
        case "repita":
            partes = [("id", bloco), nome, *vazios, ("texto", "VEZES")]
            return comando("laco", partes, desce=True)
        case "enquanto":
            return comando("laco", [("id", bloco), nome, *vazios], desce=True)
    raise ValueError(f"Comando desconhecido: {bloco}")


# --------------------------------------------------------------------------
# Kit
# --------------------------------------------------------------------------

VARIAVEIS = ["quantidade", "valor", "valor1", "valor2", "amigos", "resto", "resultado"]
OPERADORES = ["+", "-", "*", "/", "//", "%", "==", "!=", "<", ">", "<=", ">="]

# (bloco, espaços): quantas peças vão no kit. Os testes conferem se elas bastam
# para montar a solução de cada problema de problems.py.
COMANDOS = {
    ("inicio", 0): 1,
    ("fim", 0): 1,
    ("vale", 1): 2,
    ("vale", 3): 2,
    ("mostre", 1): 3,
    ("mostre", 3): 2,
    ("se", 1): 1,
    ("se", 3): 1,
    ("senao se", 1): 1,
    ("senao se", 3): 1,
    ("senao", 0): 1,
    ("fim se", 0): 1,
    ("repita", 1): 1,
    ("fim repita", 0): 1,
    ("enquanto", 1): 1,
    ("enquanto", 3): 1,
    ("fim enquanto", 0): 1,
}
ENCAIXAVEIS = {
    **{str(n): 2 if n <= 8 or n in (12, 20) else 1 for n in range(21)},
    "verdadeiro": 1,
    "falso": 1,
    "quantidade": 4,
    "valor": 6,
    "valor1": 3,
    "valor2": 3,
    "amigos": 2,
    "resto": 2,
    "resultado": 4,
    **{sinal: 2 for sinal in OPERADORES},
}


def criar_kit():
    """Todas as peças de um kit, em grupos que são cortados juntos."""
    return [
        [peca_de_comando(*c) for c, copias in COMANDOS.items() for _ in range(copias)],
        [encaixavel(b) for b, copias in ENCAIXAVEIS.items() for _ in range(copias)],
    ]


def distribuir(pecas):
    """Arruma as peças em páginas: lista de listas de (peça, x, y do corpo)."""
    paginas = []
    fundos = []  # até onde cada página já está ocupada
    prateleiras = []  # [página, topo, altura, próximo x]
    limite_x = LARGURA_PAGINA - MARGEM
    limite_y = ALTURA_PAGINA - MARGEM - RODAPE

    def lugar_para(largura, altura):
        for prateleira in prateleiras:
            if prateleira[3] + largura <= limite_x and altura <= prateleira[2]:
                return prateleira
        for pagina, fundo in enumerate(fundos):
            if fundo + altura <= limite_y:
                break
        else:
            pagina = len(paginas)
            paginas.append([])
            fundos.append(MARGEM)
        prateleiras.append([pagina, fundos[pagina], altura, MARGEM])
        fundos[pagina] += altura + ESPACO
        return prateleiras[-1]

    # Peças mais altas e largas primeiro aproveitam melhor o papel
    ordem = sorted(pecas, key=lambda p: (-(p.acima + p.altura + p.abaixo), -p.largura))
    for peca in ordem:
        prateleira = lugar_para(peca.largura, peca.acima + peca.altura + peca.abaixo)
        pagina, topo, _, x = prateleira
        paginas[pagina].append((peca, x, topo + peca.acima))
        prateleira[3] += peca.largura + ESPACO
    return paginas


# --------------------------------------------------------------------------
# Desenho
# --------------------------------------------------------------------------


def _luminancia(cor):
    canais = [
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in cor.rgb()
    ]
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def cor_do_texto(fundo):
    """Branco se o contraste for de ao menos 3:1 (letras grandes); senão, preto."""
    return white if 1.05 / (_luminancia(fundo) + 0.05) >= 3 else PRETO


def _misturar(cor, outra, parte):
    return Color(*(a + (b - a) * parte for a, b in zip(cor.rgb(), outra.rgb())))


def tracar(canvas, contorno, x0, y0):
    """Desenha um polígono, arredondando cada vértice com o seu raio."""
    caminho = canvas.beginPath()
    total = len(contorno)

    def rumo(origem, destino, distancia):
        dx, dy = destino[0] - origem[0], destino[1] - origem[1]
        fator = distancia / (dx * dx + dy * dy) ** 0.5
        return origem[0] + dx * fator, origem[1] + dy * fator

    for i, vertice in enumerate(contorno):
        entrada = rumo(vertice, contorno[i - 1], vertice[2])
        saida = rumo(vertice, contorno[(i + 1) % total], vertice[2])
        mover = caminho.lineTo if i else caminho.moveTo
        mover(x0 + entrada[0], y0 - entrada[1])
        if vertice[2]:
            # 0.5523: aproximação usual de um quarto de círculo
            c1 = rumo(vertice, contorno[i - 1], vertice[2] * (1 - 0.5523))
            c2 = rumo(vertice, contorno[(i + 1) % total], vertice[2] * (1 - 0.5523))
            caminho.curveTo(
                x0 + c1[0],
                y0 - c1[1],
                x0 + c2[0],
                y0 - c2[1],
                x0 + saida[0],
                y0 - saida[1],
            )
    caminho.close()
    canvas.drawPath(caminho, stroke=1, fill=1)


IDS = {
    texto: numero
    for numero, texto in json.loads(
        (PASTA / "blocks.json").read_text(encoding="utf-8")
    ).items()
}


def registrar_fonte():
    pdfmetrics.registerFont(TTFont(FONTE, str(FONTE_TTF)))


def desenhar(canvas, peca, x0, y0):
    """Desenha a peça com o canto do corpo em (x0, y0), y para cima."""
    contorno = _misturar(peca.cor, PRETO, 0.45)
    canvas.setLineWidth(0.35)
    canvas.setStrokeColor(contorno)
    canvas.setFillColor(peca.cor)
    tracar(canvas, peca.contorno, x0, y0)

    for tipo, x, centro, tamanho, *dados in peca.itens:
        x, y = x0 + x, y0 - centro
        if tipo == "marcador":
            bloco = dados[0]
            arquivo = f"{IDS[bloco]}_{sanitize_filename(bloco)}.jxl"
            dados = (PASTA / "arucos" / arquivo).read_bytes()
            imagem = ImageReader(Image.fromarray(imagecodecs.jpegxl_decode(dados)))
            canvas.drawImage(imagem, x, y - tamanho / 2, tamanho, tamanho)
        elif tipo == "texto":
            canvas.setFillColor(cor_do_texto(peca.cor))
            canvas.setFont(FONTE, tamanho)
            # 0.365: metade da altura das maiúsculas da JetBrains Mono
            canvas.drawString(x, y - tamanho * 0.365, dados[0])
        else:
            altura = ALTURA_VALOR + 2 * FOLGA
            raio = altura / 2 if tipo == "espaco_operador" else RAIO + FOLGA
            canvas.setFillColor(_misturar(peca.cor, white, 0.78))
            canvas.setLineWidth(0.25)
            canvas.roundRect(x, y - altura / 2, tamanho, altura, raio, stroke=1, fill=1)


def gerar(destino=PASTA / "blocks.pdf"):
    registrar_fonte()

    paginas = [pagina for grupo in criar_kit() for pagina in distribuir(grupo)]
    # invariant: o mesmo kit gera sempre o mesmo arquivo
    canvas = Canvas(str(destino), pagesize=landscape(A4), invariant=1)
    canvas.setTitle("Algoritmo Físico - blocos para imprimir")
    for numero, pagina in enumerate(paginas, 1):
        canvas.scale(mm, mm)
        for peca, x, y in pagina:
            desenhar(canvas, peca, x, ALTURA_PAGINA - y)
        canvas.setFillColor(HexColor("#666666"))
        canvas.setFont(FONTE, 2.8)
        canvas.drawString(
            MARGEM,
            RODAPE,
            f"Algoritmo Físico · página {numero} de {len(paginas)} · "
            "imprima em A4, deitado, no tamanho real (100%)",
        )
        canvas.showPage()
    canvas.save()


if __name__ == "__main__":
    gerar()
