"""Integração: o site e a API respondendo juntos, como no uso em sala."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from main import app

FOTO = ROOT / "pics" / "02-cesta-de-frutas.jpeg"


class TestApi(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_foto_enviada_pelo_site_e_direto_na_api(self):
        for rota in ("/api/", "/"):
            with self.subTest(rota):
                resposta = self.client.post(
                    rota, files={"file": ("foto.jpeg", FOTO.read_bytes())}
                )
                self.assertEqual(resposta.status_code, 200)
                self.assertEqual(resposta.json()["output"], "11")

    def test_arquivos_que_nao_sao_foto(self):
        texto = self.client.post("/api/", files={"file": ("a.txt", b"x")})
        self.assertEqual(texto.status_code, 415)

        corrompida = self.client.post("/api/", files={"file": ("a.png", b"x")})
        self.assertEqual(corrompida.status_code, 200)
        self.assertIn("Não consegui abrir", corrompida.json()["error"])

    def test_site_e_seus_arquivos_sao_servidos(self):
        pagina = self.client.get("/")
        self.assertEqual(pagina.status_code, 200)
        # Falha se o index.html foi para o commit sem o resto da pasta site/
        script = pagina.text.split('src="')[1].split('"')[0]
        self.assertEqual(self.client.get(script).status_code, 200)


if __name__ == "__main__":
    unittest.main()
