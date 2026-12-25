"""Abre as fotos, inclusive as em JPEG XL (.jxl), que o OpenCV não lê sozinho."""

import cv2
import imagecodecs
import numpy as np

# Os dois jeitos de um arquivo JPEG XL começar
ASSINATURAS_JXL = (b"\xff\x0a", b"\x00\x00\x00\x0cJXL \r\n\x87\n")


def decode(data):
    """Bytes de uma imagem para o formato do OpenCV. None se não der para abrir."""
    if data.startswith(ASSINATURAS_JXL):
        return _decode_jxl(data)
    if not data:
        return None
    return cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)


def read(path):
    """Mesma coisa, a partir de um caminho de arquivo."""
    try:
        with open(path, "rb") as arquivo:
            return decode(arquivo.read())
    except OSError:
        return None


def _decode_jxl(data):
    try:
        # Se o .jxl veio de um JPEG, o arquivo original é reconstruído byte a
        # byte e a leitura fica idêntica à dele
        return decode(imagecodecs.jpegxl_decode_jpeg(data))
    except (RuntimeError, ValueError):
        pass
    try:
        imagem = imagecodecs.jpegxl_decode(data)
    except (RuntimeError, ValueError):
        return None

    # Fotos com mais de 8 bits por cor (HDR)
    if imagem.dtype == np.uint16:
        imagem = (imagem >> 8).astype(np.uint8)
    elif imagem.dtype != np.uint8:
        imagem = (np.clip(imagem, 0, 1) * 255).astype(np.uint8)

    if imagem.ndim == 2 or imagem.shape[2] < 3:
        cinza = imagem if imagem.ndim == 2 else imagem[..., 0]
        return cv2.cvtColor(cinza, cv2.COLOR_GRAY2BGR)
    return cv2.cvtColor(imagem[..., :3], cv2.COLOR_RGB2BGR)
