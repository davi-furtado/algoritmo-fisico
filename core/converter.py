"""
converter.py — organiza o pseudocódigo lido e gera o Python equivalente.

IMPORTANTE: aqui o Python gerado serve APENAS para ser mostrado na tela, com
valor pedagógico ("olha como ficaria isso escrito de verdade"). Quem executa o
algoritmo é o interpreter.py, que não usa exec() nem gera código.

Novidade em relação ao converter.py original: a função clean(), que resolve
duas situações que apareciam nas fotos reais de sala de aula.

  a) O bloco "inicio" ou "fim" fotografado ao lado de um comando, na mesma
     altura da mesa, virava uma linha só ("inicio quantidade vale 3"), que o
     converter não conseguia interpretar.

  b) Blocos soltos largados perto do algoritmo entravam na leitura como se
     fossem parte dele (um "-" perdido, um "10" sobrando).
"""

import re

from .labels import rotulo

RECUO_PSEUDO = 2
RECUO_PYTHON = 4

ABREM_BLOCO = {"inicio", "se", "repita", "enquanto"}
FECHAM_BLOCO = {"fim", "fim se", "fim repita", "fim enquanto"}
RAMOS_DO_SE = {"senao", "senao se"}
PALAVRAS_DE_CONTROLE = {"inicio", "fim", "se", "senao", "repita", "enquanto"}

COMANDOS = {
    "inicio",
    "fim",
    "mostre",
    "se",
    "senao",
    "senao se",
    "fim se",
    "repita",
    "fim repita",
    "enquanto",
    "fim enquanto",
}


def keyword(tokens):
    """Devolve (comando, argumentos) a partir dos tokens de uma linha."""
    if not tokens:
        return "", []

    if len(tokens) >= 2 and tokens[0] == "senao" and tokens[1] == "se":
        return "senao se", tokens[2:]

    if len(tokens) >= 2 and tokens[0] == "fim":
        return " ".join(tokens[:2]), tokens[2:]

    return tokens[0], tokens[1:]


def _sem_blocos_grudados(linha):
    """
    Tira blocos de controle soltos que encostaram no fim da linha de um
    comando ("mostre quantidade senao se" vira "mostre quantidade").
    """
    tokens = linha.split()
    comando, _ = keyword(tokens)
    minimo = len(comando.split()) if comando in COMANDOS else 1
    while len(tokens) > minimo and tokens[-1] in PALAVRAS_DE_CONTROLE:
        tokens.pop()
    return " ".join(tokens)


def _perdeu_o_comando(tokens):
    """
    Diz se a linha parece um comando cujo marcador não foi lido, como "valor 7"
    (faltou o "VALER") ou "valor > 5" (faltou o "SE"). Ela fica no algoritmo
    para virar um erro explicado. As peças soltas das fotos reais, como "8",
    "- 3" e "2 9", não têm essa forma e continuam ignoradas.
    """
    if len(tokens) < 2:
        return False
    valores = [token[0].isalnum() for token in tokens]
    return tokens[0][0].isalpha() and valores[1] or valores[:3] == [True, False, True]


def clean(pseudocode):
    """
    Separa 'inicio'/'fim' em linhas próprias e descarta linhas que não formam
    nenhum comando reconhecível (blocos soltos na mesa).
    """
    if not pseudocode:
        return ""

    texto = re.sub(r"\binicio\b", "\ninicio\n", pseudocode)
    # 'fim' sozinho vira linha própria; 'fim se/repita/enquanto' fica intacto
    texto = re.sub(r"\bfim\b(?!\s+(?:se|repita|enquanto)\b)", "\nfim\n", texto)

    validas = []
    for linha in texto.split("\n"):
        linha = linha.strip()
        if not linha:
            continue
        tokens = linha.split()
        comando, _ = keyword(tokens)
        if comando in COMANDOS or "vale" in tokens or _perdeu_o_comando(tokens):
            validas.append(_sem_blocos_grudados(linha))

    # O algoritmo é o que está entre o "inicio" e o primeiro "fim". Blocos
    # soltos largados antes ou depois na mesa são descartados aqui.
    if "inicio" in validas:
        validas = validas[validas.index("inicio") :]
    if "fim" in validas:
        validas = validas[: validas.index("fim") + 1]

    return "\n".join(validas)


def indentation_levels(lines):
    nivel = 0
    niveis = []

    for linha in lines:
        comando, _ = keyword(linha.split())

        if comando in FECHAM_BLOCO:
            nivel -= 1

        # "senao" fica alinhado com o "se", um nível acima do seu corpo
        recuado = nivel - 1 if comando in RAMOS_DO_SE else nivel
        niveis.append(max(recuado, 0))

        if comando in ABREM_BLOCO:
            nivel += 1

    return niveis


def como_impresso(linha):
    """Escreve a linha com as palavras das peças: "FAÇA VALOR VALER 7"."""
    tokens = linha.split()
    if "vale" in tokens:
        meio = tokens.index("vale")
        # O espaço vazio mostra onde faltou uma peça
        variavel = [rotulo(t) for t in tokens[:meio]] or ["___"]
        valor = [rotulo(t) for t in tokens[meio + 1 :]] or ["___"]
        return " ".join(["FAÇA", *variavel, "VALER", *valor])

    comando, argumentos = keyword(tokens)
    palavras = [rotulo(comando), *(rotulo(t) for t in argumentos)]
    if comando == "repita":
        palavras.append("VEZES")
    return " ".join(palavras)


def indent_pseudocode(pseudocode):
    """Aplica o recuo visual ao pseudocódigo."""
    linhas = [l.strip() for l in pseudocode.split("\n") if l.strip()]
    if not linhas:
        return ""

    niveis = indentation_levels(linhas)
    # O "fim" fecha o algoritmo inteiro, mesmo se faltou fechar algum bloco
    if linhas[-1] == "fim":
        niveis[-1] = 0
    return "\n".join(
        " " * (n * RECUO_PSEUDO) + como_impresso(l) for l, n in zip(linhas, niveis)
    )


COMPARADORES = {"==", "!=", "<", ">", "<=", ">="}


def _expr_para_python(expressao):
    # Em Python, "5 > 3 > 1" faz duas comparações ao mesmo tempo. Os parênteses
    # mantêm a ordem do interpretador, da esquerda para a direita.
    tokens = expressao.split()
    sinais = [i for i, token in enumerate(tokens) if token in COMPARADORES]
    if len(sinais) > 1:
        aberturas = "(" * (len(sinais) - 1)
        for i in sinais[1:]:
            tokens[i - 1] += ")"
        expressao = aberturas + " ".join(tokens)
    expressao = re.sub(r"\bverdadeiro\b", "True", expressao)
    expressao = re.sub(r"\bfalso\b", "False", expressao)
    return expressao


def _podem_ser_quebradas(linhas):
    """Variáveis que recebem, direta ou indiretamente, o resultado de um "/"."""
    contas = [
        (tokens[0], tokens[2:])
        for tokens in map(str.split, linhas)
        if tokens[1:2] == ["vale"]
    ]
    quebradas = {"/"}
    while novas := {n for n, conta in contas if quebradas & {*conta}} - quebradas:
        quebradas |= novas
    return quebradas


def to_python(pseudocode):
    """Gera o Python equivalente, apenas para exibição na tela."""
    return "\n".join(texto for texto, _ in python_lines(pseudocode))


def python_lines(pseudocode):
    """
    Devolve [(linha em Python, posição da linha do pseudocódigo que a gerou)].
    A posição é None no "pass", que não vem de nenhuma peça.
    """
    linhas = [l.strip() for l in pseudocode.split("\n") if l.strip()]
    niveis = [max(n - 1, 0) for n in indentation_levels(linhas)]

    quebradas = _podem_ser_quebradas(linhas)

    resultado = []
    corpo_vazio = None  # recuo do corpo de um bloco que ainda não tem comando

    for posicao, (linha, nivel) in enumerate(zip(linhas, niveis)):
        tokens = linha.split()
        comando, argumentos = keyword(tokens)
        recuo = " " * (nivel * RECUO_PYTHON)
        args = " ".join(argumentos)

        # Em Python um bloco não pode ficar vazio
        if corpo_vazio is not None and nivel * RECUO_PYTHON < corpo_vazio:
            resultado.append((" " * corpo_vazio + "pass", None))
        corpo_vazio = None
        if "vale" not in tokens and (
            comando in RAMOS_DO_SE or comando in ABREM_BLOCO - {"inicio"}
        ):
            corpo_vazio = (nivel + 1) * RECUO_PYTHON

        if "vale" in tokens:
            variavel, valor = linha.split("vale", 1)
            python = f"{recuo}{variavel.strip()} = {_expr_para_python(valor.strip())}"
        elif comando == "mostre":
            python = f"{recuo}print({_expr_para_python(args)})"
        elif comando == "se":
            python = f"{recuo}if {_expr_para_python(args)}:"
        elif comando == "senao se":
            python = f"{recuo}elif {_expr_para_python(args)}:"
        elif comando == "senao":
            python = f"{recuo}else:"
        elif comando == "enquanto":
            python = f"{recuo}while {_expr_para_python(args)}:"
        elif comando == "repita":
            vezes = _expr_para_python(args)
            if quebradas & {*argumentos}:
                vezes = f"int({vezes})"  # range não aceita 4.0, o resultado de 8 / 2
            python = f"{recuo}for _ in range({vezes}):"
        else:
            continue  # "inicio" e fechadores não existem em Python
        resultado.append((python, posicao))

    if corpo_vazio is not None:
        resultado.append((" " * corpo_vazio + "pass", None))

    return resultado
