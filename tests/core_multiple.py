"""Lê todas as fotos de pics/ e grava os resultados em results.json."""

import sys
from json import dump, loads
from pathlib import Path

# Permite importar o pacote `core` que está na raiz do projeto
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import pipeline, reader

KIT_ANTIGO = loads((ROOT / "tests" / "blocks_kit_antigo.json").read_text())


def ler(caminho):
    """As fotos de pics/old são do kit antigo; o site só lê o atual."""
    foto = ROOT / caminho
    blocos = KIT_ANTIGO if foto.parent.name == "old" else reader.BLOCOS
    resultado = pipeline.process_file(foto, blocos)
    # Os passos têm testes próprios e deixariam o arquivo ilegível
    del resultado["steps"]
    return {"path": caminho} | resultado


if __name__ == "__main__":
    fotos = sorted((ROOT / "pics").rglob("*.jpeg"))
    results = [ler(foto.relative_to(ROOT).as_posix()) for foto in fotos]
    with open(ROOT / "tests" / "results.json", "w", encoding="utf-8") as file:
        dump(results, file, indent=2, ensure_ascii=False)
        file.write("\n")
