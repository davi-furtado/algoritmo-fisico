"""Compara as respostas da API, que precisa estar rodando, com results.json."""

from json import loads
from pathlib import Path

from httpx import post

ROOT = Path(__file__).resolve().parent.parent
URL = "http://localhost:8000/"

expected = loads((ROOT / "tests" / "results.json").read_text())
failures = 0

for item in expected:
    path = ROOT / item["path"]
    with open(path, "rb") as entry:
        response = post(URL, files={"file": entry}, timeout=30)

    data = response.json()
    if {"path": item["path"]} | data != item:
        failures += 1
        print(f"DIFERENTE {item['path']} ({response.status_code}): {data}")

print(f"{len(expected) - failures} de {len(expected)} fotos com o resultado esperado")
raise SystemExit(bool(failures))
