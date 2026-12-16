import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from prancheta import core  # noqa: E402
from prancheta.server import Manipulador  # noqa: E402

TEXTO_CIDADE = ("A cidade acordava cedo: ônibus na avenida, gente na "
                "calçada, janelas dos prédios abrindo para a rua. Na praça "
                "do bairro, a feira montava barracas e o trânsito da "
                "esquina desenhava o mapa da cidade inteira.")


class TestPalavrasChave(unittest.TestCase):
    def test_remove_stopwords_e_acentos(self):
        chaves = core.palavras_chave("Memória da casa",
                                     "a memória e a memória da casa antiga")
        palavras = [c["palavra"] for c in chaves]
        self.assertIn("memoria", palavras)
        self.assertNotIn("da", palavras)
        self.assertNotIn("e", palavras)

    def test_titulo_pesa_o_dobro(self):
        chaves = core.palavras_chave("farol", "mar mar mar sol")
        por_palavra = {c["palavra"]: c["ocorrencias"] for c in chaves}
        self.assertEqual(por_palavra["farol"], 2)
        self.assertEqual(chaves[0]["palavra"], "mar")

    def test_ordenacao_deterministica(self):
        a = core.palavras_chave("x", "onda barco onda barco vela")
        b = core.palavras_chave("x", "vela barco onda barco onda")
        self.assertEqual(a, b)


class TestTema(unittest.TestCase):
    def test_demo_e_mar(self):
        tema, pontos = core.detectar_tema(core.TEXTO_DEMO["titulo"],
                                          core.TEXTO_DEMO["texto"])
        self.assertEqual(tema, "mar")
        self.assertGreater(pontos["mar"], pontos["cidade"])

    def test_cidade(self):
        tema, _ = core.detectar_tema("Manhã na metrópole", TEXTO_CIDADE)
        self.assertEqual(tema, "cidade")

    def test_sem_lexico_vira_abstrato(self):
        tema, pontos = core.detectar_tema("Zumbido", "blorfo quixote zumbido "
                                          "tremelique qualquer coisa estranha")
        self.assertEqual(tema, "abstrato")
        self.assertTrue(all(v == 0 for v in pontos.values()))


class TestIlustracao(unittest.TestCase):
    def test_svg_deterministico(self):
        a = core.ilustrar(dict(core.TEXTO_DEMO))
        b = core.ilustrar(dict(core.TEXTO_DEMO))
        self.assertEqual(a["svg"], b["svg"])
        self.assertTrue(a["svg"].startswith("<svg"))

    def test_texto_diferente_muda_svg(self):
        a = core.ilustrar(dict(core.TEXTO_DEMO))
        outro = dict(core.TEXTO_DEMO, texto=TEXTO_CIDADE, titulo="Cidade")
        self.assertNotEqual(a["svg"], core.ilustrar(outro)["svg"])

    def test_tres_variantes_distintas(self):
        d = core.ilustrar(dict(core.TEXTO_DEMO))
        svgs = [v["svg"] for v in d["variantes"]]
        self.assertEqual(len(svgs), 3)
        self.assertEqual(len(set(svgs)), 3)
        self.assertEqual(d["svg"], svgs[0])

    def test_estilos_diferentes_de_verdade(self):
        svgs = {}
        for estilo in core.ESTILOS:
            dados = dict(core.TEXTO_DEMO, estilo=estilo)
            svgs[estilo] = core.ilustrar(dados)["svg"]
        self.assertEqual(len(set(svgs.values())), 4)
        self.assertIn('stroke-dasharray="7 4"', svgs["xilogravura"])
        self.assertIn('opacity="0.55"', svgs["aquarela"])
        self.assertIn('fill-opacity="0.95"', svgs["colagem"])

    def test_formatos(self):
        esperado = {"revista": (600, 800), "site": (960, 540),
                    "quadrado": (720, 720)}
        for formato, (largura, altura) in esperado.items():
            d = core.ilustrar(dict(core.TEXTO_DEMO, formato=formato))
            self.assertEqual(d["dimensoes"],
                             {"largura": largura, "altura": altura})
            self.assertIn(f'viewBox="0 0 {largura} {altura}"', d["svg"])

    def test_alt_text_e_paleta_e_contraste(self):
        d = core.ilustrar(dict(core.TEXTO_DEMO))
        self.assertIn("nanquim", d["alt_text"])
        self.assertIn("mar", d["alt_text"])
        self.assertEqual(len(d["paleta"]), 5)
        self.assertGreater(d["contraste_tinta_fundo"], 4.5)
        self.assertEqual(core.contraste("#000000", "#ffffff"), 21.0)

    def test_validacao(self):
        for dados in ({}, {"titulo": "x", "texto": "curto"},
                      dict(core.TEXTO_DEMO, estilo="oleo"),
                      dict(core.TEXTO_DEMO, formato="banner")):
            with self.assertRaises(core.ErroIlustracao):
                core.ilustrar(dados)


class TestDemoGrafico(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo()["svg"], core.demo()["svg"])
        self.assertEqual(core.demo()["tema"], "mar")

    def test_grafico_deterministico(self):
        g1, g2 = core.grafico_svg(), core.grafico_svg()
        self.assertEqual(g1, g2)
        self.assertIn("Palavras-chave da demo", g1)
        self.assertIn(core.demo()["palavras_chave"][0]["palavra"], g1)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara830", "porta": 8300})

    def test_pagina_prancheta(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("prancheta", corpo)
        self.assertIn("papel vegetal", corpo)
        self.assertIn("pote", corpo)

    def test_demo_api(self):
        status, corpo = self._get("/api/demo")
        d = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(d["tema"], "mar")
        self.assertEqual(len(d["variantes"]), 3)

    def test_post_ilustrar(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/ilustrar",
            data=json.dumps(core.TEXTO_DEMO).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            d = json.loads(r.read().decode("utf-8"))
        self.assertEqual(d["tema"], "mar")
        self.assertTrue(d["svg"].startswith("<svg"))
        self.assertIn("alt_text", d)

    def test_post_invalido_400(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/ilustrar",
            data=b'{"titulo": "", "texto": "x"}',
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)
        erro = json.loads(ctx.exception.read().decode("utf-8"))
        self.assertIn("erro", erro)


if __name__ == "__main__":
    unittest.main()
