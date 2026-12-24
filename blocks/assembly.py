"""Monta um algoritmo com as peças do kit, para o gabarito e as fotos de teste."""

import pdf

from core.converter import indentation_levels, keyword


def separar(linha):
    """Divide a linha em (comando, espaços depois dele, blocos encaixados)."""
    tokens = linha.split()
    if "vale" in tokens:
        meio = tokens.index("vale")
        valor = tokens[meio + 1 :]
        # Sem variável, o primeiro espaço do "FAÇA" fica vazio
        return "vale", len(valor), [*(tokens[:meio] or [None]), *valor]
    comando, argumentos = keyword(tokens)
    return comando, len(argumentos), argumentos


def montar(linhas):
    """
    Devolve ([(comando, [(peça encaixada, x, y)], x, y)], largura, altura).
    As posições são em milímetros, com y para baixo; as das peças encaixadas
    são relativas ao comando.
    """
    montagem = []
    y = 0
    largura = 0
    for linha, nivel in zip(linhas, indentation_levels(linhas)):
        comando, espacos, blocos = separar(linha)
        peca = pdf.peca_de_comando(comando, espacos)
        lugares = [item for item in peca.itens if item[0].startswith("espaco")]
        encaixadas = [
            (
                pdf.encaixavel(bloco),
                item[1] + pdf.FOLGA,
                item[2] - pdf.ALTURA_VALOR / 2,
            )
            for item, bloco in zip(lugares, blocos)
            if bloco
        ]
        x = max(nivel - 1, 0) * pdf.BRACO
        montagem.append((peca, encaixadas, x, y))
        largura = max(largura, x + peca.largura)
        y += peca.altura
    return montagem, largura, y


def desenhar(canvas, montagem, x0, y0):
    """Desenha com o canto superior esquerdo em (x0, y0), y para cima."""
    for peca, encaixadas, x, y in montagem:
        pdf.desenhar(canvas, peca, x0 + x, y0 - y)
        for encaixada, dx, dy in encaixadas:
            pdf.desenhar(canvas, encaixada, x0 + x + dx, y0 - y - dy)
