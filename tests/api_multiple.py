"""Compara as respostas da API, que precisa estar rodando, com results.json."""

from json import loads
from pathlib import Path

from httpx import post

ROOT = Path(__file__).resolve().parent.parent
URL = "http://localhost:8000/"

expected = loads((ROOT / "tests" / "results.json").read_text("utf-8"))
failures = 0

# O site não lê mais o kit antigo, das fotos de pics/old
expected = [item for item in expected if "/old/" not in item["path"]]
for item in expected:
    path = ROOT / item["path"]
    with open(path, "rb") as entry:
        response = post(URL, files={"file": entry}, timeout=30)

    data = response.json()
    data.pop("steps", None)
    if {"path": item["path"]} | data != item:
        failures += 1
        print(f"DIFERENTE {item['path']} ({response.status_code}): {data}")

print(f"{len(expected) - failures} de {len(expected)} fotos com o resultado esperado")
raise SystemExit(bool(failures))
