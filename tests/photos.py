"""
Gera pics: imagens que imitam fotos do kit montado sobre uma mesa.

Uso: uv run tests/photos.py

São imagens sintéticas: as peças são desenhadas por blocks/pdf.py e recebem
desalinhamento, sombra, perspectiva, iluminação irregular, ruído e compressão.
Há uma por problema de blocks/problems.py e outras com erros comuns.
"""

import random
import sys
import unicodedata
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "blocks")]

import assembly
import cv2
import imagecodecs
import numpy as np
import pdf
import problems
import pypdfium2
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

PASTA = ROOT / "pics"
LARGURA, ALTURA = 1200, 1600  # foto em pé, como a de um celular

# nome: (linhas, peças soltas na mesa, giro da foto em graus)
EXTRAS = {
    "de-cabeca-para-baixo": (["mostre 12 - 4"], [], 180),
    "foto-deitada": (["valor vale 9", "mostre valor"], [], 90),
    "pecas-soltas": (["valor vale 9", "mostre valor"], ["3", "+", "resto", "20"], 0),
    "sem-fim-repita": (["repita 3", "mostre 9"], [], 0),
    "fim-trocado": (["repita 3", "mostre 9", "fim enquanto"], [], 0),
    "fim-sobrando": (["mostre 9", "fim se"], [], 0),
    "variavel-sem-valor": (["mostre quantidade"], [], 0),
    "faca-sem-variavel": (["vale 3 + 8", "mostre resultado"], [], 0),
    "laco-infinito": (["enquanto 20 != 3", "mostre 4", "fim enquanto"], [], 0),
    "divisao-por-zero": (["mostre 8 / 0"], [], 0),
    "sem-mostre": (["valor vale 9"], [], 0),
    "sem-fim": (["valor vale 9", "mostre valor"], [], 0),
    "sem-inicio": (["valor vale 9", "mostre valor"], [], 0),
}


def desenhar_pecas(linhas, soltas, sorteio):
    """Devolve as peças em BGRA, com fundo transparente, a 4 pixels por mm."""
    montagem, largura, altura = assembly.montar(linhas)
    borda = 12
    altura_soltas = 60 if soltas else 0
    # Peças soltas não podem ficar mais largas que o algoritmo
    largura = max(largura, 72 * len(soltas))
    pagina = (largura + 2 * borda, altura + 2 * borda + altura_soltas)
    arquivo = BytesIO()
    canvas = Canvas(arquivo, pagesize=[lado * mm for lado in pagina])
    canvas.scale(mm, mm)

    def colocar(peca, x, y, giro):
        canvas.saveState()
        canvas.translate(x, pagina[1] - y)
        canvas.rotate(giro)
        pdf.desenhar(canvas, peca, 0, 0)
        canvas.restoreState()

    def torto(limite):
        return sorteio.uniform(-limite, limite)

    for peca, encaixadas, x, y in montagem:
        x0, y0 = borda + x + torto(0.7), borda + y + torto(0.4)
        colocar(peca, x0, y0, torto(0.4))
        for encaixada, dx, dy in encaixadas:
            colocar(encaixada, x0 + dx + torto(0.8), y0 + dy + torto(0.6), torto(1.5))
    for i, bloco in enumerate(soltas):
        y = borda + altura + 30 + torto(4)
        colocar(pdf.encaixavel(bloco), borda + i * 72, y, torto(35))

    canvas.save()
    folha = pypdfium2.PdfDocument(arquivo.getvalue())[0]
    imagem = folha.render(scale=4 / mm, fill_color=(0, 0, 0, 0), maybe_alpha=True)
    return imagem.to_numpy().copy()


def mesa(rng):
    """Tampo de madeira: veios compridos sobre uma cor sorteada."""
    veios = rng.normal(size=(ALTURA // 4, LARGURA // 100 + 2)).astype(np.float32)
    veios = cv2.resize(veios, (LARGURA, ALTURA), interpolation=cv2.INTER_CUBIC)
    finos = rng.normal(size=(ALTURA, LARGURA // 60)).astype(np.float32)
    finos = cv2.resize(finos, (LARGURA, ALTURA), interpolation=cv2.INTER_LINEAR)
    cores = [(150, 185, 212), (95, 130, 165), (60, 80, 105), (200, 205, 208)]
    cor = np.array(cores[rng.integers(len(cores))], np.float32)
    return cor * (1 + 0.05 * veios + 0.025 * finos)[..., None]


def fotografar(linhas, semente, soltas=(), giro=0):
    sorteio = random.Random(semente)
    rng = np.random.default_rng(semente)
    pecas = desenhar_pecas(linhas, soltas, sorteio)
    h, w = pecas.shape[:2]

    # Enquadra o algoritmo na foto, com inclinação e perspectiva leves
    if giro % 180:
        escala = min(LARGURA / h, ALTURA / w)
    else:
        escala = min(LARGURA / w, ALTURA / h)
    escala = min(escala * sorteio.uniform(0.86, 0.94), 1.1)
    angulo = np.radians(giro + sorteio.uniform(-3, 3))
    cantos = np.array([[-w, -h], [w, -h], [w, h], [-w, h]], np.float32) / 2 * escala
    rotacao = np.array(
        [[np.cos(angulo), np.sin(angulo)], [-np.sin(angulo), np.cos(angulo)]]
    )
    destino = cantos @ rotacao + [LARGURA / 2, ALTURA / 2]
    destino += rng.uniform(-14, 14, destino.shape)
    origem = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    matriz = cv2.getPerspectiveTransform(origem, destino.astype(np.float32))
    pecas = cv2.warpPerspective(
        pecas, matriz, (LARGURA, ALTURA), flags=cv2.INTER_AREA
    ).astype(np.float32)

    alfa = pecas[..., 3:] / 255
    sombra = cv2.GaussianBlur(np.roll(alfa, (7, 5), (0, 1)), (0, 0), 6)[..., None]
    foto = mesa(rng) * (1 - 0.45 * sombra)
    # Papel impresso tem menos contraste que a tela
    foto = foto * (1 - alfa) + (pecas[..., :3] * 0.86 + 18) * alfa

    # Luz mais forte de um lado
    y, x = np.mgrid[-1 : 1 : ALTURA * 1j, -1 : 1 : LARGURA * 1j]
    direcao = rng.uniform(0, 2 * np.pi)
    luz = 0.92 + 0.13 * (x * np.cos(direcao) + y * np.sin(direcao))
    foto *= luz[..., None]
    foto = cv2.GaussianBlur(foto, (0, 0), 0.8) + rng.normal(0, 3, foto.shape)
    return np.clip(foto, 0, 255).astype(np.uint8)


def nome_de_arquivo(titulo):
    simples = unicodedata.normalize("NFD", titulo.lower())
    letras = "".join(c if c.isalnum() else " " for c in simples if ord(c) < 128)
    return "-".join(letras.split())


def cenas():
    """Pares (nome do arquivo, argumentos de fotografar)."""
    for numero, problema in enumerate(problems.PROBLEMAS, 1):
        nome = f"{numero:02}-{nome_de_arquivo(problema.titulo)}.jxl"
        yield nome, (problema.linhas, numero)
    for semente, (nome, (linhas, soltas, giro)) in enumerate(EXTRAS.items(), 100):
        inteiro = [*linhas]
        if nome != "sem-inicio":
            inteiro.insert(0, "inicio")
        if nome != "sem-fim":
            inteiro.append("fim")
        yield f"extra-{nome}.jxl", (inteiro, semente, soltas, giro)


if __name__ == "__main__":
    pdf.registrar_fonte()
    PASTA.mkdir(parents=True, exist_ok=True)
    for nome, argumentos in cenas():
        foto = fotografar(*argumentos)
        _, jpeg = cv2.imencode(".jpeg", foto, [cv2.IMWRITE_JPEG_QUALITY, 82])
        # Transcodificação sem perdas: o JPEG pode ser reconstruído
        (PASTA / nome).write_bytes(imagecodecs.jpegxl_encode_jpeg(jpeg.tobytes()))
