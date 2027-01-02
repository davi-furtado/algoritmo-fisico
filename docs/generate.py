"""
Gera erros-e-cores.md, a documentação dos erros e das cores do código.

Uso: uv run docs/generate.py

Os textos dos erros vêm de core/errors.py, e cada algoritmo errado daqui é
executado de verdade: o documento mostra o que o aluno vê na tela.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "blocks")]

import pdf

from core import converter, interpreter
from core.errors import ERROS, ErroDeAlgoritmo

DESTINO = ROOT / "docs" / "erros-e-cores.md"

# código do erro: algoritmo que o provoca (None se depende só da foto)
SECOES = {
    "Erros de montagem": {
        "falta_inicio": "mostre 9\nfim",
        "falta_fim": "inicio\nmostre 9",
        "falta_fechador": "inicio\nrepita 3\nmostre 9\nfim",
        "fechador_trocado": "inicio\nrepita 3\nmostre 9\nfim enquanto\nfim",
        "fechador_sobrando": "inicio\nmostre 9\nfim se\nfim",
        "senao_sem_se": "inicio\nrepita 3\nmostre 9\nsenao\nfim repita\nfim",
        "depois_do_senao": (
            "inicio\nse 3 > 5\nmostre 1\nsenao\nmostre 2\nsenao\nmostre 3\nfim se\nfim"
        ),
        "falta_variavel": "inicio\nvale 7\nfim",
        "variavel_errada": "inicio\n3 vale 7\nfim",
        "bloco_desconhecido": "inicio\nvalor 7\nmostre valor\nfim",
    },
    "Erros em contas e perguntas": {
        "espaco_vazio": "inicio\nmostre\nfim",
        "conta_incompleta": "inicio\nmostre 3 +\nfim",
        "falta_sinal": "inicio\nmostre 3 2\nfim",
        "bloco_sobrando": "inicio\nmostre 3 mostre 2\nfim",
    },
    "Erros durante a execução": {
        "variavel_sem_valor": "inicio\nmostre valor\nvalor vale 7\nfim",
        "divisao_por_zero": "inicio\nmostre 8 / 0\nfim",
        "numero_grande": (
            "inicio\nvalor vale 9\nenquanto verdadeiro\nvalor vale valor * valor\n"
            "fim enquanto\nfim"
        ),
        "vezes_quebradas": "inicio\nrepita 7 / 2\nmostre 9\nfim repita\nfim",
        "laco_infinito": (
            "inicio\nvalor vale 1\nenquanto valor <= 3\nmostre valor\nfim enquanto\nfim"
        ),
        "voltas_demais": (
            "inicio\nrepita 20 * 20\nrepita 20 * 20\nrepita 20 * 20\nmostre 9\n"
            "fim repita\nfim repita\nfim repita\nfim"
        ),
        "blocos_demais_dentro": None,
        "nada_mostrado": "inicio\nvalor vale 7\nfim",
    },
    "Problemas com a foto": {
        "nenhum_bloco": None,
        "sem_algoritmo": None,
        "kit_antigo": None,
        "imagem_invalida": None,
        "foto_nao_analisada": None,
    },
}

OBSERVACOES = {
    "bloco_desconhecido": (
        "Costuma ser um comando cujo quadradinho não foi lido. Peças soltas na mesa, "
        "como um número sozinho, não têm essa forma e são ignoradas."
    ),
    "blocos_demais_dentro": (
        "Proteção interna: um kit não tem peças suficientes para chegar a este limite."
    ),
    "fechador_trocado": (
        "Se o fechador encontrado pertence a um bloco de fora, o erro é "
        "`falta_fechador`: quem falta é o fechador do bloco de dentro."
    ),
    "senao_sem_se": (
        "Acontece também quando o `SENÃO` vem depois do `FIM SE`. Só é ignorado o "
        "`SENÃO` encostado no fim de outra linha, que é uma peça solta na mesa."
    ),
    "laco_infinito": (
        "É o único erro que também mostra a saída: as primeiras 8 linhas, para o "
        "aluno ver o que se repetia."
    ),
}

# cor em blocks/pdf.py: (peças, equivalente em Python)
CORES = {
    "algoritmo": ("`INÍCIO`, `FIM`", "não aparece"),
    "atribuir": ("`FAÇA`, `VALER`", "`=`"),
    "mostrar": ("`DIGA`", "`print`"),
    "condicao": ("`SE`, `SENÃO SE`, `SENÃO`, `FIM SE`", "`if`, `elif`, `else`"),
    "laco": (
        "`REPITA`, `VEZES`, `ENQUANTO`, `FIM REPITA`, `FIM ENQUANTO`",
        "`for`, `_`, `in`, `range`, `int`, `while`",
    ),
    "valor": ("números, `VERDADEIRO`, `FALSO`", "números, `True`, `False`"),
    "variavel": ("variáveis, como `VALOR`", "o mesmo nome, em minúsculas"),
    "operador": (
        "`+` `-` `×` `/` `//` `%`, `=` `!=` `<` `>` `<=` `>=`",
        "`+` `-` `*` `/` `//` `%`, `==` `!=` `<` `>` `<=` `>=`",
    ),
}
NOMES_DAS_CORES = {
    "algoritmo": "vermelho",
    "atribuir": "verde",
    "mostrar": "amarelo",
    "condicao": "azul",
    "laco": "ciano",
    "valor": "laranja",
    "variavel": "rosa",
    "operador": "roxo",
}

INTRODUCAO = """\
<!-- Gerado por docs/generate.py. Edite aquele arquivo, não este. -->

# Erros e cores do código

- [Como um erro é mostrado](#como-um-erro-é-mostrado)
{indice}
- [Cores do código](#cores-do-código)

## Como um erro é mostrado

Cada erro é uma pequena explicação para o aluno, em até quatro partes:

1. **título**: o que aconteceu;
2. **Por que isso acontece**: a ideia por trás da regra;
3. **Como consertar**: que peça colocar, trocar ou tirar;
4. **Um exemplo que funciona**: um algoritmo certo, quando ajuda.

Quando o erro é de uma linha específica, ela fica marcada em vermelho no
pseudocódigo e no Python, conforme a aba aberta; abaixo, essa linha aparece com
`◀`. Nos erros de montagem só há o pseudocódigo, porque o Python depende de os
blocos estarem completos. O programa mostra um erro por
vez: depois de consertar o primeiro, uma nova foto pode revelar outro.

### Onde mudar

Os textos ficam em `core/errors.py`, no dicionário `ERROS`, e podem ser
reescritos para a idade da turma. Trechos entre chaves, como `{{bloco}}`, são
trocados pelo nome da peça e precisam ser mantidos. Depois de mudar um texto:

```powershell
uv run docs/generate.py
uv run tests/core_multiple.py
uv run python -m unittest discover tests
```

O primeiro comando atualiza este documento, o segundo, os resultados esperados
das fotos, e o terceiro confere tudo, inclusive se os exemplos funcionam.

### Na API

| Campo | Conteúdo |
| --- | --- |
| `error` | título, ou `null` quando não há erro |
| `help.why` | por que isso acontece |
| `help.fix` | como consertar |
| `help.example` | pseudocódigo do exemplo, ou vazio |
| `help.line` | linha marcada no pseudocódigo, contando de 1, ou `null` |
| `help.python_line` | a mesma linha no Python, ou `null` se não houver |

O código de cada erro, como `falta_fim`, só é usado dentro do programa.
"""

TEXTO_DAS_CORES = """\
## Cores do código

O pseudocódigo, o Python e os exemplos das explicações usam as cores das peças
do kit. Como o comando em Python tem a cor da peça equivalente, o aluno consegue
ligar um ao outro: `DIGA` e `print` são amarelos.

| Cor | Na peça | Na tela | Pseudocódigo | Python |
| --- | --- | --- | --- | --- |
{tabela}

As cores da tela são versões mais claras das impressas, para dar boa leitura no
fundo escuro. O que não tem peça, como `(`, `)`, `:` e `pass`, fica na cor normal
do texto, assim como `___`, que indica um espaço vazio no `FAÇA`.

O sinal `=` muda de cor conforme a aba, porque muda de sentido:

- no pseudocódigo, `=` compara dois valores e é roxo, como os outros sinais;
- em Python, `=` guarda um valor e é verde, como o `FAÇA`; a comparação é `==`,
  em roxo.

A cor nunca é a única pista: as palavras continuam escritas, e a linha com erro
também é anunciada para leitores de tela.

### Onde mudar

| Arquivo | O que define |
| --- | --- |
| `frontend/src/highlight.js` | o grupo de cada palavra |
| `frontend/src/index.css` | as cores na tela, nas classes `.token-...` |
| `blocks/pdf.py` | as cores impressas, em `CORES` |

Não é usada nenhuma biblioteca de cores de código: o vocabulário dos blocos é
pequeno, e as prontas não conhecem o pseudocódigo do kit. Depois de mudar as
cores, execute `npm run build` na pasta `frontend/` e gere este documento de
novo.
"""


def provocar(codigo, algoritmo):
    """Executa o algoritmo errado e confere se ele dá mesmo aquele erro."""
    saida, erro = interpreter.execute(algoritmo)
    if erro is None and not saida:
        erro = ErroDeAlgoritmo("nada_mostrado")
    if erro is None or erro.codigo != codigo:
        raise ValueError(f"O exemplo de {codigo} não provoca esse erro")
    return erro


def bloco_de_codigo(algoritmo, linha=None):
    linhas = converter.indent_pseudocode(algoritmo).split("\n")
    if linha is not None:
        linhas[linha] += "  ◀"
    return "\n".join(["```text", *linhas, "```"])


def descrever(codigo, algoritmo):
    if algoritmo:
        erro = provocar(codigo, algoritmo)
    else:
        erro = ErroDeAlgoritmo(codigo, bloco="3 + 2")
    partes = [f"### {erro.titulo}", f"Código: `{codigo}`"]
    if codigo in OBSERVACOES:
        partes.append(f"> {OBSERVACOES[codigo]}")
    if algoritmo:
        partes += ["Algoritmo com o erro:", bloco_de_codigo(algoritmo, erro.linha)]
    partes += [
        f"**Por que isso acontece:** {erro.porque}",
        f"**Como consertar:** {erro.conserto}",
    ]
    if erro.exemplo:
        exemplo = f"inicio\n{erro.exemplo}\nfim"
        partes += ["Um exemplo que funciona:", bloco_de_codigo(exemplo)]
    return "\n\n".join(partes)


def tabela_de_cores():
    css = (ROOT / "frontend/src/index.css").read_text(encoding="utf-8")
    na_tela = dict(re.findall(r"\.token-(\w+) \{\s*color: (#\w+);", css))
    linhas = []
    for grupo, (pecas, python) in CORES.items():
        impressa = "#" + pdf.CORES[grupo].hexval()[2:]
        linhas.append(
            f"| {NOMES_DAS_CORES[grupo]} | `{impressa}` | `{na_tela[grupo]}` "
            f"| {pecas} | {python} |"
        )
    return "\n".join(linhas)


def gerar():
    documentados = {codigo for erros in SECOES.values() for codigo in erros}
    if documentados != set(ERROS):
        raise ValueError(f"Falta documentar: {set(ERROS) ^ documentados}")

    indice = "\n".join(
        f"- [{titulo}](#{titulo.lower().replace(' ', '-')})" for titulo in SECOES
    )
    partes = [INTRODUCAO.format(indice=indice).strip()]
    for titulo, erros in SECOES.items():
        partes.append(f"## {titulo}")
        partes += [descrever(*item) for item in erros.items()]
    partes.append(TEXTO_DAS_CORES.format(tabela=tabela_de_cores()).strip())
    return "\n\n".join(partes) + "\n"


if __name__ == "__main__":
    DESTINO.write_text(gerar(), encoding="utf-8")
