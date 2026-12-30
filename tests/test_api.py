"""Integração: o site e a API respondendo juntos, como no uso em sala."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import cv2
import imagecodecs
from fastapi.testclient import TestClient

from core import images
from main import app

FOTO = ROOT / "pics" / "02-cesta-de-frutas.jxl"


class TestApi(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_foto_enviada_pelo_site_e_direto_na_api(self):
        for rota in ("/api/", "/"):
            with self.subTest(rota):
                resposta = self.client.post(
                    rota, files={"file": ("foto.jxl", FOTO.read_bytes())}
                )
                self.assertEqual(resposta.status_code, 200)
                self.assertEqual(resposta.json()["output"], "11")

    def test_jxl_que_nao_veio_de_um_jpeg(self):
        pixels = cv2.cvtColor(images.read(FOTO), cv2.COLOR_BGR2RGB)
        nativa = imagecodecs.jpegxl_encode(pixels)
        resposta = self.client.post("/api/", files={"file": ("foto.jxl", nativa)})
        self.assertEqual(resposta.json()["output"], "11")

    def test_copia_em_jpeg_para_o_navegador(self):
        resposta = self.client.post(
            "/api/preview", files={"file": ("foto.jxl", FOTO.read_bytes())}
        )
        self.assertEqual(resposta.headers["content-type"], "image/jpeg")
        self.assertTrue(resposta.content.startswith(b"\xff\xd8"))

    def test_jxl_estragado(self):
        arquivo = {"file": ("a.jxl", b"\xff\x0alixo")}
        corrompida = self.client.post("/api/", files=arquivo)
        self.assertIn("Não consegui abrir", corrompida.json()["error"])
        previa = self.client.post("/api/preview", files=arquivo)
        self.assertEqual(previa.status_code, 415)

    def test_arquivos_que_nao_sao_foto(self):
        texto = self.client.post("/api/", files={"file": ("a.txt", b"x")})
        self.assertEqual(texto.status_code, 415)

        corrompida = self.client.post("/api/", files={"file": ("a.png", b"x")})
        self.assertEqual(corrompida.status_code, 200)
        self.assertIn("Não consegui abrir", corrompida.json()["error"])

    @unittest.skipUnless(
        (ROOT / "frontend" / "dist").is_dir(),
        "rode `npm run build` em frontend/ para testar o site",
    )
    def test_site_e_seus_arquivos_sao_servidos(self):
        pagina = self.client.get("/")
        self.assertEqual(pagina.status_code, 200)
        script = pagina.text.split('src="')[1].split('"')[0]
        self.assertEqual(self.client.get(script).status_code, 200)


if __name__ == "__main__":
    unittest.main()
