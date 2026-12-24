from pydantic import BaseModel, Field


class ErrorHelp(BaseModel):
    """Explicação do erro, escrita para o aluno."""

    why: str = Field(description="Por que isso é um erro.")
    fix: str = Field(description="O que mudar nas peças para consertar.")
    example: str = Field(
        description="Pseudocódigo de um algoritmo certo, ou vazio se não houver."
    )
    line: int | None = Field(
        description=(
            "Linha do pseudocódigo em que está o erro, contando a partir de 1. "
            "É nulo quando o erro não é de uma linha específica."
        )
    )
    python_line: int | None = Field(
        description=(
            "A mesma linha no código Python. É nulo também quando não há código "
            "Python, como nos erros de montagem."
        )
    )


class Step(BaseModel):
    """Um passo da execução, para rodar o algoritmo linha a linha."""

    line: int = Field(description="Linha do pseudocódigo, contando de 1.")
    python_line: int | None = Field(
        description=(
            "Linha equivalente em Python. É nulo quando não existe, como nos "
            "blocos que fecham."
        )
    )
    text: str = Field(description="O que aconteceu neste passo.")
    variables: dict[str, str] = Field(
        description="Valor de cada variável depois do passo."
    )
    output: str | None = Field(description="Linha mostrada na tela, se houver.")
    error: bool = Field(description="Se a execução parou neste passo por um erro.")


class ConversionResponse(BaseModel):
    """Resultado do reconhecimento, conversão e execução do algoritmo."""

    pseudocode: str | None = Field(
        description="Pseudocódigo reconhecido e formatado a partir da imagem.",
        examples=["INÍCIO\n  DIGA 1\nFIM"],
    )
    python: str | None = Field(
        description="Código Python gerado a partir do pseudocódigo reconhecido.",
        examples=["print(1)"],
    )
    output: str | None = Field(
        description="Saída produzida pela execução do código Python.",
        examples=["1"],
    )
    error: str | None = Field(
        default=None,
        description=(
            "Título do erro encontrado. É nulo quando o algoritmo "
            "é processado com sucesso."
        ),
        examples=[None, "O algoritmo rodou, mas não mostrou nada"],
    )
    help: ErrorHelp | None = Field(
        default=None,
        description="Explicação do erro. É nulo quando não há erro.",
    )
    steps: list[Step] = Field(
        default=[],
        description=(
            "Passos da execução, até um limite. Fica vazio quando o algoritmo "
            "nem chega a começar."
        ),
    )


class ErrorResponse(BaseModel):
    """Formato das respostas de erro geradas pela API."""

    detail: str = Field(
        description="Descrição do erro ocorrido.",
        examples=["Formato de arquivo não suportado."],
    )


class ValidationErrorItem(BaseModel):
    """Detalhe de um erro de validação do FastAPI."""

    loc: list[str | int] = Field(
        description="Local do campo inválido na requisição.",
        examples=[["body", "file"]],
    )
    msg: str = Field(
        description="Mensagem explicando o erro de validação.",
        examples=["Field required"],
    )
    type: str = Field(
        description="Código do tipo de erro de validação.",
        examples=["missing"],
    )


class ValidationErrorResponse(BaseModel):
    """Formato da resposta para requisições que não passam na validação."""

    detail: list[ValidationErrorItem] = Field(
        description="Lista de erros encontrados na requisição."
    )
