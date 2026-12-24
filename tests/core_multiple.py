import sys
from json import dump
from pathlib import Path

# Permite importar o pacote `core` que está na raiz do projeto
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import pipeline

results = [
    {"path": f"pics/{path.name}"} | pipeline.process_file(path)
    for path in sorted((ROOT / "pics").iterdir())
]

with open(ROOT / "tests" / "results.json", "w") as file:
    dump(results, file, indent=2)
