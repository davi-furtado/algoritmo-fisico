"""
pipeline.py — ponto de entrada único do núcleo.

Este é o arquivo que a API, a interface desktop e o app Flet devem chamar.
Nenhum deles precisa saber como o leitor, o conversor ou o interpretador
funcionam por dentro. Se um dia a leitura mudar, muda aqui e as três frentes
mudam juntas.
"""

import ast
import logging

import cv2
import numpy as np

from . import converter, interpreter, reader
from .errors import ErroDeAlgoritmo

logger = logging.getLogger(__name__)


def _python_valido(codigo):
    """Algoritmo incompleto gera Python quebrado, que não deve ser mostrado."""
    try:
        ast.parse(codigo)
    except SyntaxError:
        return False
    return True


def _linhas_no_python(clean):
    """{posição no pseudocódigo: linha em Python, contada de 1}"""
    return {
        origem: numero
        for numero, (_, origem) in enumerate(converter.python_lines(clean), 1)
        if origem is not None
    }


def _resultado(erro=None, clean="", python="", output="", steps=()):
    ajuda = None
    if erro:
        exemplo = f"inicio\n{erro.exemplo}\nfim" if erro.exemplo else ""
        ajuda = {
            "why": erro.porque,
            "fix": erro.conserto,
            "example": converter.indent_pseudocode(exemplo),
            "line": None if erro.linha is None else erro.linha + 1,
            # Sem código Python na tela, não há linha para apontar
            "python_line": _linhas_no_python(clean).get(erro.linha) if python else None,
        }
    return {
        "pseudocode": converter.indent_pseudocode(clean),
        "python": python,
        "output": output,
        "error": erro.titulo if erro else None,
        "help": ajuda,
        "steps": list(steps),
    }


def _passos_da_tela(passos, clean):
    """Passos com as linhas contadas de 1, no pseudocódigo e no Python."""
    no_python = _linhas_no_python(clean)
    return [
        {
            "line": passo["linha"] + 1,
            "python_line": no_python.get(passo["linha"]),
            "text": passo["texto"],
            "variables": passo["variaveis"],
            "output": passo["saida"],
            "error": passo["erro"],
        }
        for passo in passos
    ]


def process_image(image, blocos=reader.BLOCOS) -> dict:
    """
    Recebe uma imagem do OpenCV e devolve um dicionário com:
      pseudocode, python, output, error, help, steps
    """
    try:
        raw = reader.read_blocks(image, blocos)
    except reader.KitAntigo:
        return _resultado(ErroDeAlgoritmo("kit_antigo"))
    except (cv2.error, IndexError, TypeError, ValueError):
        logger.exception("Falha ao analisar a foto")
        return _resultado(ErroDeAlgoritmo("foto_nao_analisada"))

    if not raw or not raw.strip():
        return _resultado(ErroDeAlgoritmo("nenhum_bloco"))

    clean = converter.clean(raw)
    if not set(clean.split("\n")) - {"", "inicio", "fim"}:
        return _resultado(ErroDeAlgoritmo("sem_algoritmo"), clean)

    python = converter.to_python(clean)
    if not (interpreter.bem_montado(clean) and _python_valido(python)):
        python = ""

    output, erro, passos = interpreter.execute_steps(clean)

    # Algoritmo que roda mas não mostra nada quase sempre é foto incompleta ou
    # bloco "mostre" faltando. Silenciar isso confunde mais do que ajuda.
    if not erro and not output.strip():
        erro = ErroDeAlgoritmo("nada_mostrado")

    return _resultado(erro, clean, python, output, _passos_da_tela(passos, clean))


def process_file(path, blocos=reader.BLOCOS) -> dict:
    """Mesma coisa, a partir de um caminho de arquivo."""
    image = cv2.imread(path)
    if image is None:
        return _resultado(ErroDeAlgoritmo("imagem_invalida"))
    return process_image(image, blocos)


def process_bytes(data) -> dict:
    """Mesma coisa, a partir dos bytes da imagem (útil no app e na API)."""
    array = np.frombuffer(data, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        return _resultado(ErroDeAlgoritmo("imagem_invalida"))
    return process_image(image)
