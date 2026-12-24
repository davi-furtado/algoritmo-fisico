"""Como cada bloco aparece impresso na peça e escrito na tela."""

ROTULOS = {
    "inicio": "INÍCIO",
    "mostre": "DIGA",
    "vale": "VALER",
    "senao": "SENÃO",
    "senao se": "SENÃO SE",
    "*": "×",
    "==": "=",
}


def rotulo(bloco):
    """Texto impresso no bloco: "mostre" é "DIGA", "valor1" é "VALOR1"."""
    return ROTULOS.get(bloco, bloco.upper())
