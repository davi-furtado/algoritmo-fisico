"""
interpreter.py - executa o pseudocódigo diretamente, sem gerar nem rodar
código Python.

POR QUE ISSO SUBSTITUI O executor.py ORIGINAL

O executor antigo montava um texto em Python, chamava exec() para rodá-lo e
usava multiprocessing para poder matar o processo caso o algoritmo entrasse em
laço infinito. Três problemas:

  1. multiprocessing não funciona de forma confiável dentro de um app Android.
     Só isso já inviabilizaria o app.
  2. exec() executa qualquer coisa que estiver no texto. Num app distribuído
     para escolas, isso é uma porta aberta que não precisa existir.
  3. Quando algo dava errado, a criança via a mensagem de erro do Python
     ("unexpected indent", "invalid syntax"), que não significa nada para ela.

Aqui o pseudocódigo é interpretado passo a passo. O laço infinito é controlado
por um contador de passos, sem precisar de processo separado. E os erros saem
em português, explicando a ideia por trás da regra (veja errors.py).
"""

import operator

from .errors import ErroDeAlgoritmo
from .labels import rotulo

LIMITE_PASSOS = 200_000
LIMITE_LINHAS_SAIDA = 200
# Passos guardados para rodar linha a linha. O maior dos 30 problemas usa menos
# da metade disso.
LIMITE_PASSOS_GUARDADOS = 300
# Sem este limite, "valor vale valor * valor" dentro de um laço cria números
# gigantes que travam o computador antes de o limite de passos ser atingido.
LIMITE_NUMERO = 10**15


# --------------------------------------------------------------------------
# Avaliação de expressões
# --------------------------------------------------------------------------

COMPARADORES = {"==", "!=", "<", ">", "<=", ">="}
ADITIVOS = {"+", "-"}
MULTIPLICATIVOS = {"*", "/", "%", "//"}

CONTAS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "//": operator.floordiv,
    "%": operator.mod,
    "==": operator.eq,
    "!=": operator.ne,
    "<": operator.lt,
    ">": operator.gt,
    "<=": operator.le,
    ">=": operator.ge,
}


def _valor_do_token(token, variaveis):
    if token == "verdadeiro":
        return True
    if token == "falso":
        return False
    if token.isdigit():
        return int(token)
    if token in variaveis:
        return variaveis[token]
    raise ErroDeAlgoritmo("variavel_sem_valor", bloco=rotulo(token), variavel=token)


def _aplicar(sinal, a, b):
    try:
        resultado = CONTAS[sinal](a, b)
    except ZeroDivisionError:
        raise ErroDeAlgoritmo("divisao_por_zero", sinal=rotulo(sinal)) from None
    if abs(resultado) > LIMITE_NUMERO:
        raise ErroDeAlgoritmo("numero_grande")
    return resultado


def _avaliar_nivel(tokens, variaveis, operadores, proximo_nivel):
    valor = proximo_nivel(tokens, variaveis)
    while tokens and tokens[0] in operadores:
        sinal = tokens.pop(0)
        direita = proximo_nivel(tokens, variaveis)
        valor = _aplicar(sinal, valor, direita)
    return valor


def _termo(tokens, variaveis):
    return _valor_do_token(tokens.pop(0), variaveis)


def _produto(tokens, variaveis):
    return _avaliar_nivel(tokens, variaveis, MULTIPLICATIVOS, _termo)


def _soma(tokens, variaveis):
    return _avaliar_nivel(tokens, variaveis, ADITIVOS, _produto)


def avaliar(tokens, variaveis, linha):
    """
    Avalia uma expressão já conferida por conferir_expressao(). `linha` é a
    posição do comando, para o erro apontar o lugar certo.
    """
    try:
        return _avaliar_nivel(list(tokens), variaveis, COMPARADORES, _soma)
    except ErroDeAlgoritmo as erro:
        erro.linha = linha
        raise


def conferir_expressao(tokens, bloco, linha):
    """
    Confere se valores e sinais se alternam, sem fazer a conta. Assim o erro
    aparece mesmo numa linha que nunca chegaria a ser executada. `bloco` é o
    comando que precisa da expressão.
    """
    if not tokens:
        raise ErroDeAlgoritmo("espaco_vazio", linha, bloco=rotulo(bloco))

    anterior = None
    for token in tokens:
        if token in PALAVRAS_DE_COMANDO:
            raise ErroDeAlgoritmo("bloco_sobrando", linha, bloco=rotulo(token))
        espera_valor = anterior is None or anterior in CONTAS
        if espera_valor and token in CONTAS:
            lado, sinal = ("depois", anterior) if anterior else ("antes", token)
            raise ErroDeAlgoritmo(
                "conta_incompleta", linha, lado=lado, sinal=rotulo(sinal)
            )
        if not espera_valor and token not in CONTAS:
            raise ErroDeAlgoritmo(
                "falta_sinal", linha, antes=rotulo(anterior), depois=rotulo(token)
            )
        anterior = token

    if anterior in CONTAS:
        raise ErroDeAlgoritmo(
            "conta_incompleta", linha, lado="depois", sinal=rotulo(anterior)
        )


# --------------------------------------------------------------------------
# Montagem da árvore de comandos
# --------------------------------------------------------------------------


def _separar(linha):
    tokens = linha.split()
    if len(tokens) >= 2 and tokens[0] == "senao" and tokens[1] == "se":
        return "senao se", tokens[2:]
    if len(tokens) >= 2 and tokens[0] == "fim":
        return " ".join(tokens[:2]), tokens[2:]
    return (tokens[0], tokens[1:]) if tokens else ("", [])


CONTROLE = {
    "inicio",
    "fim",
    "se",
    "senao",
    "senao se",
    "fim se",
    "repita",
    "fim repita",
    "enquanto",
    "fim enquanto",
}

# Peças que dão ordens e por isso não podem entrar numa conta
PALAVRAS_DE_COMANDO = {"mostre", "vale", *" ".join(CONTROLE).split()}

FECHADORES = {"fim", "fim se", "fim repita", "fim enquanto"}


def _limpar_expressao(tokens):
    """
    Descarta blocos de controle grudados no fim de uma expressão.

    Nas fotos de sala de aula é comum um bloco solto ("senao se", "fim
    enquanto") ficar encostado na linha do comando. Como nenhuma palavra de
    controle pode fazer parte de uma conta, tudo que sobra no fim e é
    palavra de controle é bloco perdido, não parte do algoritmo.
    """
    limpos = list(tokens)
    while limpos and limpos[-1] in CONTROLE:
        limpos.pop()
    return limpos


def _fechar(linhas, posicao, abertos):
    """
    Confere se o último bloco aberto foi fechado com o seu próprio fechador.
    Cada "fim" tem uma função só: trocar um pelo outro é erro do algoritmo.
    """
    abertura, linha = abertos[-1]
    atual = _separar(linhas[posicao])[0] if posicao < len(linhas) else ""

    if atual == f"fim {abertura}":
        return posicao + 1
    if atual in ("senao", "senao se"):
        raise ErroDeAlgoritmo("senao_sem_se", posicao, bloco=rotulo(atual))

    # Se o fechador encontrado é de um bloco de fora, o de dentro foi esquecido
    de_fora = {f"fim {comando}" for comando, _ in abertos[:-1]}
    if atual in ("", "fim") or atual in de_fora:
        raise ErroDeAlgoritmo("falta_fechador", linha, abertura=rotulo(abertura))
    raise ErroDeAlgoritmo(
        "fechador_trocado", posicao, abertura=rotulo(abertura), errado=rotulo(atual)
    )


def _nome_da_variavel(tokens, posicao):
    """Confere o espaço entre "FAÇA" e "VALER", que recebe uma variável só."""
    if not tokens:
        raise ErroDeAlgoritmo("falta_variavel", posicao)
    nome = tokens[0]
    if (
        len(tokens) > 1
        or nome.isdigit()
        or nome in CONTAS
        or nome in PALAVRAS_DE_COMANDO
        or nome in ("verdadeiro", "falso")
    ):
        bloco = " ".join(rotulo(token) for token in tokens)
        raise ErroDeAlgoritmo("variavel_errada", posicao, bloco=bloco)
    return nome


def montar(linhas, posicao=0, abertos=()):
    """
    Transforma a lista de linhas numa árvore de comandos. `abertos` tem o
    (comando, posição) de cada bloco que ainda não foi fechado.
    Devolve (lista_de_comandos, proxima_posicao).
    """
    comandos = []

    while posicao < len(linhas):
        linha = linhas[posicao]
        comando, argumentos = _separar(linha)

        if comando in FECHADORES or comando in ("senao", "senao se"):
            if not abertos and comando in ("senao", "senao se"):
                raise ErroDeAlgoritmo("senao_sem_se", posicao, bloco=rotulo(comando))
            if not abertos and comando != "fim":
                abertura = rotulo(comando.removeprefix("fim "))
                raise ErroDeAlgoritmo("fechador_sobrando", posicao, abertura=abertura)
            return comandos, posicao

        if comando == "inicio":
            posicao += 1
            continue

        tokens = linha.split()
        inicio = posicao

        if "vale" in tokens:
            meio = tokens.index("vale")
            nome = _nome_da_variavel(tokens[:meio], posicao)
            expressao = _limpar_expressao(tokens[meio + 1 :])
            comandos.append(("atribuir", inicio, nome, expressao))
            posicao += 1

        elif comando == "mostre":
            comandos.append(("mostrar", inicio, _limpar_expressao(argumentos)))
            posicao += 1

        elif comando == "se":
            dentro = (*abertos, ("se", inicio))
            corpo, posicao = montar(linhas, posicao + 1, dentro)
            ramos = [("se", inicio, _limpar_expressao(argumentos), corpo)]
            senao = None  # (linha, corpo)

            while posicao < len(linhas):
                atual, args_atual = _separar(linhas[posicao])
                if atual not in ("senao", "senao se"):
                    break
                if senao is not None:
                    raise ErroDeAlgoritmo(
                        "depois_do_senao", posicao, bloco=rotulo(atual)
                    )
                ramo = posicao
                corpo, posicao = montar(linhas, posicao + 1, dentro)
                if atual == "senao":
                    senao = (ramo, corpo)
                else:
                    ramos.append((atual, ramo, _limpar_expressao(args_atual), corpo))

            posicao = _fechar(linhas, posicao, dentro)
            comandos.append(("se", inicio, ramos, senao, posicao - 1))

        elif comando in ("repita", "enquanto"):
            dentro = (*abertos, (comando, inicio))
            corpo, posicao = montar(linhas, posicao + 1, dentro)
            posicao = _fechar(linhas, posicao, dentro)
            expressao = _limpar_expressao(argumentos)
            comandos.append((comando, inicio, expressao, corpo, posicao - 1))

        else:
            bloco = " ".join(rotulo(token) for token in tokens)
            raise ErroDeAlgoritmo("bloco_desconhecido", posicao, bloco=bloco)

    return comandos, posicao


def _conferir_expressoes(comandos):
    """Confere todas as contas e perguntas, na ordem em que estão na mesa."""
    for tipo, linha, *partes in comandos:
        if tipo == "atribuir":
            conferir_expressao(partes[1], "vale", linha)
        elif tipo == "mostrar":
            conferir_expressao(partes[0], "mostre", linha)
        elif tipo == "se":
            ramos, senao, _ = partes
            for comando, linha_do_ramo, condicao, corpo in ramos:
                conferir_expressao(condicao, comando, linha_do_ramo)
                _conferir_expressoes(corpo)
            if senao:
                _conferir_expressoes(senao[1])
        else:
            expressao, corpo, _ = partes
            conferir_expressao(expressao, tipo, linha)
            _conferir_expressoes(corpo)


def montar_algoritmo(pseudocode):
    """
    Monta o algoritmo inteiro e confere se ele vai do "inicio" ao "fim".
    Devolve (lista_de_comandos, posição do "fim").
    """
    linhas = [l.strip() for l in pseudocode.split("\n") if l.strip()]
    if "inicio" not in linhas:
        raise ErroDeAlgoritmo("falta_inicio")
    comandos, posicao = montar(linhas)
    if posicao == len(linhas):
        raise ErroDeAlgoritmo("falta_fim")
    _conferir_expressoes(comandos)
    return comandos, posicao


# --------------------------------------------------------------------------
# Execução
# --------------------------------------------------------------------------


class _Estado:
    def __init__(self):
        self.variaveis = {}
        self.saida = []
        self.passos = 0
        self.guardados = []

    def anotar(self, linha, explicar, *dados, saida=None):
        """
        Guarda um passo para rodar linha a linha. `explicar` recebe os `dados`
        e só é chamada enquanto há espaço, para não atrasar os laços compridos.
        """
        if len(self.guardados) < LIMITE_PASSOS_GUARDADOS:
            self.guardados.append(
                self._criar_passo(linha, explicar(*dados), saida, erro=False)
            )

    def encerrar(self, linha, texto, erro=False):
        """Guarda o último passo, mesmo que o limite já tenha sido atingido."""
        if len(self.guardados) >= LIMITE_PASSOS_GUARDADOS:
            texto = f"Aqui só aparecem os primeiros {LIMITE_PASSOS_GUARDADOS} passos. {texto}"
        self.guardados.append(self._criar_passo(linha, texto, None, erro))

    def _criar_passo(self, linha, texto, saida, erro):
        return {
            "linha": linha,
            "texto": texto,
            "variaveis": {
                rotulo(nome): _formatar(valor) for nome, valor in self.variaveis.items()
            },
            "saida": saida,
            "erro": erro,
        }

    def passo(self):
        self.passos += 1
        if self.passos > LIMITE_PASSOS:
            raise _Interrompido


class _Interrompido(Exception):
    """O limite de passos acabou. Guarda o laço aberto que deu mais voltas."""

    voltas = 0
    laco = ("repita", None)

    def registrar(self, voltas, comando, linha):
        if voltas > self.voltas:
            self.voltas = voltas
            self.laco = (comando, linha)


def _formatar(valor):
    if valor is True:
        return "VERDADEIRO"
    if valor is False:
        return "FALSO"
    if isinstance(valor, float):
        # Vírgula, como na escola, e sem as casas todas de 10 / 3
        return f"{valor:.10f}".rstrip("0").rstrip(".").replace(".", ",")
    return str(valor)


def _numero_de_vezes(expressao, variaveis, linha):
    vezes = avaliar(expressao, variaveis, linha)
    if vezes != int(vezes):
        texto = f"{vezes:.2f}".rstrip("0").replace(".", ",")
        raise ErroDeAlgoritmo("vezes_quebradas", linha, vezes=texto)
    # 8 / 2 dá 4.0, que é um número de vezes válido, e VERDADEIRO vale 1
    return int(vezes)


# ----- Explicações de cada passo ------------------------------------------


def _com_valores(expressao, variaveis):
    """Troca as variáveis pelos valores: "VALOR + 1" vira "4 + 1"."""
    return " ".join(
        _formatar(variaveis[t]) if t in variaveis else rotulo(t) for t in expressao
    )


def _explicar_valor(expressao, variaveis, valor, acao, destino):
    """Explica um "FAÇA" ou "DIGA". `acao` e `destino`: "guarda", "em ..."."""
    if len(expressao) > 1:
        conta = _com_valores(expressao, variaveis)
        return f"Calcula {conta}, que dá {_formatar(valor)}, e {acao} {destino}."
    if expressao[0] in variaveis:
        nome = rotulo(expressao[0])
        return (
            f'Pega o valor de "{nome}", que é {_formatar(valor)}, e {acao} {destino}.'
        )
    return f"{acao.capitalize()} {_formatar(valor)} {destino}."


def _explicar_pergunta(expressao, variaveis, valor, se_verdadeiro, se_falso):
    resposta = "VERDADEIRO" if valor else "FALSO"
    if expressao[0] in ("verdadeiro", "falso") and len(expressao) == 1:
        pergunta = f"A resposta é {resposta}"
    else:
        verbo = "é" if isinstance(valor, bool) else "conta como"
        pergunta = f"{_com_valores(expressao, variaveis)} {verbo} {resposta}"
    return f"{pergunta}, então {se_verdadeiro if valor else se_falso}."


def _explicar_repita(volta, vezes):
    if vezes <= 0:
        return "Não há voltas para fazer, então sai da repetição."
    if volta > vezes:
        feitas = "a única volta" if vezes == 1 else f"as {vezes} voltas"
        return f"Já fez {feitas}, então sai da repetição."
    return f"Começa a volta {volta} de {vezes}."


def _explicar_volta(volta, comando):
    return f'Fim da volta {volta}. Retorna para o "{rotulo(comando)}".'


def _explicar_inicio():
    return "O algoritmo começa aqui."


def _explicar_senao():
    return 'Nenhuma pergunta deu VERDADEIRO, então faz o que está no "SENÃO".'


def _explicar_fim_se():
    return 'O "SE" termina aqui.'


# --------------------------------------------------------------------------


def _executar(comandos, estado):
    variaveis = estado.variaveis
    for tipo, linha, *partes in comandos:
        estado.passo()

        if tipo == "atribuir":
            nome, expressao = partes
            valor = avaliar(expressao, variaveis, linha)
            # A conta é explicada com o valor que a variável tinha antes dela
            antes = dict(variaveis)
            variaveis[nome] = valor
            destino = f'em "{rotulo(nome)}"'
            estado.anotar(
                linha, _explicar_valor, expressao, antes, valor, "guarda", destino
            )

        elif tipo == "mostrar":
            (expressao,) = partes
            valor = avaliar(expressao, variaveis, linha)
            texto = _formatar(valor)
            if len(estado.saida) <= LIMITE_LINHAS_SAIDA:
                estado.saida.append(texto)
            dados = (expressao, variaveis, valor, "mostra", "na tela")
            estado.anotar(linha, _explicar_valor, *dados, saida=texto)

        elif tipo == "se":
            _escolher(*partes, estado)

        else:
            _repetir(tipo, linha, *partes, estado)


def _escolher(ramos, senao, fim, estado):
    # Para onde ir quando cada pergunta dá FALSO
    proximos = [comando for comando, *_ in ramos[1:]]
    proximos.append("senao" if senao else "fim se")

    for (_, linha, condicao, corpo), proximo in zip(ramos, proximos):
        valor = avaliar(condicao, estado.variaveis, linha)
        dados = (condicao, estado.variaveis, valor)
        destino = f'pula para o "{rotulo(proximo)}"'
        estado.anotar(linha, _explicar_pergunta, *dados, "entra aqui", destino)
        if valor:
            _executar(corpo, estado)
            break
    else:
        if senao:
            linha, corpo = senao
            estado.anotar(linha, _explicar_senao)
            _executar(corpo, estado)

    estado.anotar(fim, _explicar_fim_se)


def _repetir(tipo, linha, expressao, corpo, fim, estado):
    voltas = 0
    if tipo == "repita":
        vezes = _numero_de_vezes(expressao, estado.variaveis, linha)

    def continua():
        if tipo == "repita":
            estado.anotar(linha, _explicar_repita, voltas + 1, vezes)
            return voltas < vezes
        valor = avaliar(expressao, estado.variaveis, linha)
        dados = (expressao, estado.variaveis, valor)
        entrada = f"começa a volta {voltas + 1}"
        estado.anotar(linha, _explicar_pergunta, *dados, entrada, "sai da repetição")
        return valor

    try:
        while continua():
            voltas += 1
            estado.passo()
            _executar(corpo, estado)
            estado.anotar(fim, _explicar_volta, voltas, tipo)
    except _Interrompido as interrupcao:
        interrupcao.registrar(voltas, tipo, linha)
        raise


def bem_montado(pseudocode):
    """Diz se os blocos formam um algoritmo, sem executá-lo."""
    try:
        montar_algoritmo(pseudocode)
    except ErroDeAlgoritmo:
        return False
    return True


def execute(pseudocode):
    """
    Executa o pseudocódigo. Devolve (saida, erro), em que `erro` é um
    ErroDeAlgoritmo ou None. Só o laço infinito traz os dois: o começo da saída
    ajuda a ver o que se repetia.
    """
    saida, erro, _ = execute_steps(pseudocode)
    return saida, erro


def execute_steps(pseudocode):
    """
    Como execute(), mas devolve também a lista de passos para rodar linha a
    linha. Ela fica vazia se o algoritmo nem chega a começar.
    """
    estado = _Estado()

    try:
        comandos, fim = montar_algoritmo(pseudocode)
        estado.anotar(0, _explicar_inicio)
        _executar(comandos, estado)
        estado.encerrar(fim, "O algoritmo termina aqui.")
    except _Interrompido as interrupcao:
        comando, linha = interrupcao.laco
        codigo = "laco_infinito" if comando == "enquanto" else "voltas_demais"
        erro = ErroDeAlgoritmo(codigo, linha)
        estado.encerrar(linha, f"{erro.titulo}.", erro=True)
        texto = "\n".join(estado.saida[:8])
        return (texto + "\n..." if texto else ""), erro, estado.guardados
    except ErroDeAlgoritmo as erro:
        # Erro de montagem: não há nenhum passo para mostrar
        if estado.guardados:
            estado.encerrar(erro.linha, f"{erro.titulo}.", erro=True)
        return "", erro, estado.guardados
    except RecursionError:
        return "", ErroDeAlgoritmo("blocos_demais_dentro"), []

    saida = "\n".join(estado.saida[:LIMITE_LINHAS_SAIDA])
    if len(estado.saida) > LIMITE_LINHAS_SAIDA:
        saida += "\n..."
    return saida, None, estado.guardados
