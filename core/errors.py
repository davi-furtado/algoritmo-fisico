"""
errors.py - as explicações de erro que a criança lê na tela.

Todos os textos ficam aqui. Cada erro tem um título (o que aconteceu), um
porquê (a ideia por trás da regra), um conserto (o que fazer com as peças) e,
quando ajuda, um exemplo de algoritmo certo. Trechos como {bloco} são
preenchidos por quem encontrou o erro.

Os exemplos usam os nomes de blocks.json, sem o "inicio" e o "fim". Os testes
executam todos eles, para nunca ensinar algo que não funciona.
"""

from typing import NamedTuple


class Explicacao(NamedTuple):
    titulo: str
    porque: str
    conserto: str
    exemplo: str = ""


EXEMPLO_FECHADOR = {
    "SE": "valor vale 7\nse valor > 5\nmostre valor\nfim se",
    "REPITA": "repita 3\nmostre 9\nfim repita",
    "ENQUANTO": (
        "valor vale 1\nenquanto valor <= 3\nmostre valor\n"
        "valor vale valor + 1\nfim enquanto"
    ),
}

EXEMPLO_ESPACO = {
    "DIGA": "mostre 9",
    "VALER": "valor vale 9\nmostre valor",
    "SE": EXEMPLO_FECHADOR["SE"],
    "SENÃO SE": (
        "valor vale 7\nse valor > 9\nmostre 1\nsenao se valor > 5\nmostre 2\nfim se"
    ),
    "REPITA": EXEMPLO_FECHADOR["REPITA"],
    "ENQUANTO": EXEMPLO_FECHADOR["ENQUANTO"],
}

EXEMPLO_SENAO = "valor vale 4\nse valor > 5\nmostre 1\nsenao\nmostre 0\nfim se"

ERROS = {
    # ----- Montagem -------------------------------------------------------
    "falta_inicio": Explicacao(
        'Faltou o bloco "INÍCIO"',
        "O computador precisa saber por onde começar. Ele procura o "
        '"INÍCIO" e segue as peças a partir dali, uma por uma.',
        'Coloque o bloco vermelho "INÍCIO" em cima da primeira peça. Se ele já '
        "está lá, confira se apareceu inteiro na foto.",
        "mostre 9",
    ),
    "falta_fim": Explicacao(
        'Faltou o bloco "FIM"',
        "Todo algoritmo tem começo e final. O computador segue as peças uma por "
        'uma e só sabe que acabou quando encontra o "FIM".',
        'Coloque o bloco vermelho "FIM" embaixo da última peça. Se ele já está '
        "lá, confira se apareceu inteiro na foto.",
        "mostre 9",
    ),
    "falta_fechador": Explicacao(
        'Faltou o bloco "{fechador}"',
        'O "{abertura}" abre um grupo de peças. O "{fechador}" mostra onde esse '
        "grupo termina. Sem ele, o computador não sabe quais peças estão dentro "
        "e quais estão fora.",
        'Coloque o "{fechador}" depois da última peça que faz parte do "{abertura}".',
        "{exemplo_fechador}",
    ),
    "fechador_trocado": Explicacao(
        'O "{abertura}" foi fechado com o bloco errado',
        "Cada bloco que abre tem o seu próprio bloco que fecha, como uma tampa que "
        'só serve no seu pote. O "{errado}" não fecha o "{abertura}".',
        'Troque "{errado}" por "{fechador}".',
        "{exemplo_fechador}",
    ),
    "fechador_sobrando": Explicacao(
        'Sobrou o bloco "{fechador}"',
        'O "{fechador}" só serve para fechar um "{abertura}", e não há nenhum '
        '"{abertura}" aberto antes dele.',
        'Tire o "{fechador}" ou coloque o "{abertura}" que estava faltando.',
        "{exemplo_fechador}",
    ),
    "senao_sem_se": Explicacao(
        'O "{bloco}" está fora de um "SE"',
        'O "{bloco}" diz o que fazer quando a pergunta do "SE" tem resposta '
        'FALSO. Sem um "SE" aberto, não há pergunta.',
        'Coloque o "{bloco}" entre o "SE" e o "FIM SE", ou tire essa peça.',
        EXEMPLO_SENAO,
    ),
    "depois_do_senao": Explicacao(
        'O "{bloco}" veio depois de um "SENÃO"',
        'O "SENÃO" é a última opção: ele cuida de todos os casos que sobraram. '
        "Por isso nenhuma outra opção pode vir depois dele.",
        'Deixe só um "SENÃO" em cada "SE", logo antes do "FIM SE". Os "SENÃO SE" '
        "ficam antes dele.",
        "valor vale 7\nse valor > 9\nmostre 1\nsenao se valor > 5\nmostre 2\n"
        "senao\nmostre 3\nfim se",
    ),
    "falta_variavel": Explicacao(
        'Faltou a variável no bloco "FAÇA"',
        "A variável é como uma caixa com nome. O computador precisa saber em qual "
        "caixa guardar o valor.",
        'Encaixe uma peça rosa, como "VALOR", no espaço entre "FAÇA" e "VALER".',
        "valor vale 7\nmostre valor",
    ),
    "variavel_errada": Explicacao(
        'O "FAÇA" não pode guardar um valor em "{bloco}"',
        'O espaço entre "FAÇA" e "VALER" é só para o nome da caixa onde o valor '
        "vai ficar, e esse nome é sempre uma única peça rosa.",
        'Deixe só uma peça rosa, como "VALOR", entre "FAÇA" e "VALER". Confira '
        "também se não há outra peça encostada nessa linha.",
        "valor vale 7\nmostre valor",
    ),
    "bloco_desconhecido": Explicacao(
        'Não entendi a linha "{bloco}"',
        "Cada linha precisa começar com um comando, que diz ao computador o que fazer.",
        'Comece a linha com um comando, como "DIGA" ou "FAÇA". Se ele já está lá, '
        "confira se todos os quadradinhos pretos e brancos da linha apareceram "
        "inteiros na foto.",
        "mostre 9",
    ),
    # ----- Contas e perguntas ---------------------------------------------
    "espaco_vazio": Explicacao(
        'Ficou um espaço vazio no bloco "{bloco}"',
        'O "{bloco}" precisa de um valor para funcionar: um número, uma variável '
        "ou uma conta.",
        "Encaixe a peça que falta no espaço vazio. Se ela já está lá, confira se "
        "o quadradinho preto e branco dela apareceu inteiro na foto.",
        "{exemplo_espaco}",
    ),
    "conta_incompleta": Explicacao(
        'Falta um valor {lado} do sinal "{sinal}"',
        "Um sinal sempre trabalha com dois valores, um de cada lado, como em 3 + 2.",
        'Encaixe um número ou uma variável {lado} do "{sinal}".',
        "mostre 3 + 2",
    ),
    "falta_sinal": Explicacao(
        'Falta um sinal entre "{antes}" e "{depois}"',
        "Há dois valores lado a lado, e o computador não sabe o que fazer com eles: "
        "somar, comparar, dividir?",
        'Coloque um sinal roxo entre "{antes}" e "{depois}", ou tire um dos dois.',
        "mostre 3 + 2",
    ),
    "bloco_sobrando": Explicacao(
        'Sobrou o bloco "{bloco}" no meio da linha',
        "Dentro de uma conta só podem entrar números, variáveis e sinais.",
        'Tire o "{bloco}" dessa linha. Se ele faz parte do algoritmo, coloque-o '
        "na linha de baixo.",
        "valor vale 7\nmostre valor",
    ),
    # ----- Execução -------------------------------------------------------
    "variavel_sem_valor": Explicacao(
        'A variável "{bloco}" ainda está vazia',
        "O computador lê as peças de cima para baixo. Quando chegou nesta linha, "
        'ninguém tinha guardado um valor em "{bloco}".',
        'Antes desta linha, coloque um "FAÇA {bloco} VALER" com o valor que você '
        "quer guardar.",
        "{variavel} vale 7\nmostre {variavel}",
    ),
    "divisao_por_zero": Explicacao(
        "Não dá para dividir por zero",
        "Dividir é repartir em partes iguais. Se você tem 8 balas e nenhum amigo "
        "para receber, não há como repartir.",
        'Troque o valor que está depois do "{sinal}" por um diferente de zero. Se '
        "for uma variável, veja que valor ela tem nessa hora.",
        "mostre 8 / 2",
    ),
    "numero_grande": Explicacao(
        "O número ficou grande demais",
        "O resultado passou do limite que este programa consegue calcular. Isso "
        "costuma acontecer quando uma multiplicação se repete muitas vezes.",
        "Diminua o número de repetições ou use números menores.",
        "valor vale 2\nrepita 4\nvalor vale valor * 2\nfim repita\nmostre valor",
    ),
    "vezes_quebradas": Explicacao(
        'O "REPITA" recebeu um número quebrado',
        "Dá para repetir algo 3 ou 4 vezes, mas não {vezes} vezes. A quantidade de "
        "repetições precisa ser um número inteiro.",
        'Use um número inteiro no "REPITA". Para dividir e ficar só com a parte '
        'inteira, use o sinal "//".',
        "repita 7 // 2\nmostre 9\nfim repita",
    ),
    "laco_infinito": Explicacao(
        'O "ENQUANTO" não parou de repetir',
        'O "ENQUANTO" repete até a resposta da sua pergunta virar FALSO. Aqui ela '
        "continuou VERDADEIRO, e o algoritmo ficaria rodando para sempre. Isso se "
        "chama laço infinito.",
        'Dentro do "ENQUANTO", mude o valor da variável que está na pergunta, para '
        "que uma hora a resposta vire FALSO.",
        EXEMPLO_FECHADOR["ENQUANTO"],
    ),
    "voltas_demais": Explicacao(
        "O algoritmo tem repetições demais",
        'Quando um "REPITA" fica dentro de outro, as vezes se multiplicam. Aqui a '
        "conta ficou tão grande que o programa parou antes do final.",
        'Diminua os números dos blocos "REPITA".',
        "repita 2\nrepita 3\nmostre 9\nfim repita\nfim repita",
    ),
    "blocos_demais_dentro": Explicacao(
        "Há blocos demais um dentro do outro",
        "O programa tem um limite de grupos que consegue abrir ao mesmo tempo.",
        "Feche alguns grupos antes de abrir outros.",
    ),
    "nada_mostrado": Explicacao(
        "O algoritmo rodou, mas não mostrou nada",
        "O computador faz as contas em silêncio. Só aparece na tela o que você "
        'manda mostrar com o bloco "DIGA".',
        'Coloque um "DIGA" com o valor que você quer ver. Se já existe um, veja se '
        'ele apareceu na foto e se não ficou dentro de um "SE" com resposta FALSO '
        'ou de um "ENQUANTO" ou "REPITA" que não repetiu.',
        "valor vale 7\nmostre valor",
    ),
    # ----- Foto -----------------------------------------------------------
    "nenhum_bloco": Explicacao(
        "Nenhum bloco foi encontrado na foto",
        "O programa reconhece cada peça pelo quadradinho preto e branco. Se ele "
        "estiver escuro, borrado, cortado ou coberto, a peça não é vista.",
        "Tire outra foto com mais luz, de cima, com o algoritmo inteiro aparecendo.",
    ),
    "sem_algoritmo": Explicacao(
        "Encontrei peças, mas elas não formam um algoritmo",
        "Números, variáveis e sinais sozinhos não dizem o que fazer. Quem dá as "
        'ordens são os comandos, como "DIGA" e "FAÇA".',
        'Monte as peças entre o "INÍCIO" e o "FIM", com pelo menos um comando, e '
        "confira se tudo aparece na foto.",
        "mostre 9",
    ),
    "kit_antigo": Explicacao(
        "As peças da foto são de um kit antigo",
        "Os quadradinhos das peças mudaram, e o programa só reconhece os novos.",
        "Peça ao professor ou à professora o kit atual, impresso do arquivo "
        "blocks/blocks.pdf.",
    ),
    "imagem_invalida": Explicacao(
        "Não consegui abrir essa imagem",
        "O arquivo pode estar incompleto ou não ser uma foto.",
        "Escolha outra foto ou tire uma nova.",
    ),
    "foto_nao_analisada": Explicacao(
        "Não consegui analisar a foto",
        "Algo nessa imagem atrapalhou a leitura das peças.",
        "Tire outra foto com mais luz, de cima, com o algoritmo inteiro aparecendo.",
    ),
}


class ErroDeAlgoritmo(Exception):
    """
    Erro que a criança precisa entender. `linha` é a posição da peça que causou
    o erro na lista de linhas do algoritmo, ou None se não houver uma.
    """

    def __init__(self, codigo, linha=None, **dados):
        if "abertura" in dados:
            dados["fechador"] = f"FIM {dados['abertura']}"
            dados["exemplo_fechador"] = EXEMPLO_FECHADOR[dados["abertura"]]
        if codigo == "espaco_vazio":
            dados["exemplo_espaco"] = EXEMPLO_ESPACO[dados["bloco"]]

        textos = (texto.format(**dados) for texto in ERROS[codigo])
        self.titulo, self.porque, self.conserto, self.exemplo = textos
        self.codigo = codigo
        self.linha = linha
        super().__init__(self.titulo)
