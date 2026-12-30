import asyncio
import socket
import webbrowser
from pathlib import Path
from threading import Timer
from typing import Annotated

import cv2
from fastapi import (
    FastAPI,
    File,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from core import images, pipeline
from schemas import ConversionResponse, ErrorResponse, ValidationErrorResponse

PORT = 80
FALLBACK_PORT = 8000

# Instância principal da aplicação FastAPI
app = FastAPI(
    title="API Algoritmo Físico",
    description="API responsável por converter imagens de pseudocódigo em código Python e executá-lo.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# O site chama /api/. A raiz continua valendo para quem usa a API diretamente.
@app.post("/api/", include_in_schema=False)
@app.post(
    "/",
    summary="Converte imagem para código",
    description="Recebe uma imagem e retorna o código correspondente em pseudocódigo e Python.",
    response_description="Objeto JSON contendo a saída da execução, o pseudocódigo e o código Python traduzido.",
    response_model=ConversionResponse,
    responses={
        415: {
            "model": ErrorResponse,
            "description": "O arquivo enviado não possui um formato de imagem suportado.",
        },
        422: {
            "model": ValidationErrorResponse,
            "description": "A requisição não contém o campo de upload obrigatório.",
        },
        500: {
            "model": ErrorResponse,
            "description": "Ocorreu um erro interno ao processar a imagem.",
        },
    },
)
async def convert(
    file: Annotated[
        UploadFile,
        File(
            description=(
                "Imagem contendo os blocos físicos do algoritmo. "
                "Formatos aceitos: JPG, JPEG, PNG, BMP, WEBP ou JXL."
            )
        ),
    ],
) -> ConversionResponse:
    """Processa o upload de uma imagem contendo marcadores ArUco de pseudocódigo.

    A função valida o tipo do arquivo, lê os marcadores ArUco para gerar o pseudocódigo,
    converte-o para Python, interpreta o algoritmo e retorna o resultado. A imagem é
    processada em memória, sem ser gravada em disco.

    Args:
        file (UploadFile): O arquivo de imagem enviado via formulário (`multipart/form-data`).

    Raises:
        HTTPException [415]: Se a extensão ou MIME type do arquivo não for suportado.
        HTTPException [500]: Se ocorrer um erro interno inesperado no servidor.

    Returns:
        ConversionResponse: Objeto contendo:
            - `output`: Saída de texto gerada pela execução do código Python.
            - `pseudocode`: Pseudocódigo formatado e indentado.
            - `python`: Código-fonte traduzido em Python.
            - `error`: Título do erro, quando houver.
            - `help`: Explicação do erro, com o porquê, o conserto e um exemplo.
            - `steps`: Passos da execução, para rodar linha a linha.
    """
    content_type = (file.content_type or "").lower()
    supported_types = {
        "image/jpeg": ".jpeg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/bmp": ".bmp",
        "image/webp": ".webp",
        "image/jxl": ".jxl",
    }

    ext = Path(str(file.filename)).suffix.lower()
    if ext not in supported_types.values():
        ext = supported_types.get(content_type, ext)

    if ext not in supported_types.values():
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Formato de arquivo não suportado. Use JPG, JPEG, PNG, BMP, WEBP ou JXL.",
        )

    try:
        content = await file.read()
        # Em outra thread, para um envio demorado não travar os demais
        result = await asyncio.to_thread(pipeline.process_bytes, content)
    except (OSError, RuntimeError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno ao processar a imagem. ({error})",
        ) from error

    return ConversionResponse(**result)


@app.post("/api/preview", include_in_schema=False)
async def preview(file: UploadFile) -> Response:
    """Cópia em JPEG, para o navegador que não mostra o formato da foto."""
    content = await file.read()
    image = await asyncio.to_thread(images.decode, content)
    if image is None:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)
    _, jpeg = cv2.imencode(".jpeg", image)
    return Response(jpeg.tobytes(), media_type="image/jpeg")


@app.get("/index.html", include_in_schema=False)
def clean_index() -> RedirectResponse:
    """Tira o index.html do endereço."""
    return RedirectResponse("/", status.HTTP_302_FOUND)


# Site compilado pelo "npm run build", que não vai para o repositório. Sem ele,
# só a API funciona. Fica por último para não esconder as rotas da API.
SITE = Path(__file__).parent / "frontend" / "dist"
if SITE.is_dir():
    app.mount("/", StaticFiles(directory=SITE, html=True))


def local_network_ip() -> str | None:
    """Endereço deste computador na rede local, ou None se estiver sem rede."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            # Em UDP, connect só escolhe a placa de rede: nada é enviado
            sock.connect(("192.168.0.1", 80))
            return sock.getsockname()[0]
        except OSError:
            return None


def available_port() -> int:
    """PORT, ou FALLBACK_PORT quando a primeira está ocupada ou bloqueada."""
    try:
        socket.create_server(("0.0.0.0", PORT)).close()
    except OSError:
        return FALLBACK_PORT
    return PORT


if __name__ == "__main__":
    from uvicorn import run

    port = available_port()
    # O navegador já usa a porta 80 quando o endereço não traz outra
    suffix = "" if port == 80 else f":{port}"
    url = f"http://localhost{suffix}"
    ip = local_network_ip()
    if SITE.is_dir():
        print(f"\n  Algoritmo Físico aberto em {url}")
        if ip:
            print(f"  No celular, na mesma rede Wi-Fi: http://{ip}{suffix}")
        # Espera o servidor subir antes de abrir o navegador
        Timer(1.5, webbrowser.open, [url]).start()
    else:
        print(f"\n  Só a API está no ar, em {url}")
        print("  Para ter o site, execute na pasta frontend/:")
        print("  npm install && npm run build")
    print("  Para encerrar, feche esta janela ou aperte Ctrl+C.\n", flush=True)
    run(app, host="0.0.0.0", port=port, log_level="warning")
