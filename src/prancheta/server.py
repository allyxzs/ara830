"""Servidor local 127.0.0.1:8300 — só biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

LIMITE_CORPO = 64 * 1024


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        dados = corpo if isinstance(corpo, bytes) else corpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def _json(self, codigo, obj):
        self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

    def do_GET(self):
        if self.path == "/":
            self._enviar(200, PAGINA, "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara830", "porta": 8300})
        elif self.path == "/api/demo":
            self._json(200, core.demo())
        else:
            self._json(404, {"erro": "rota não encontrada"})

    def do_POST(self):
        if self.path != "/api/ilustrar":
            self._json(404, {"erro": "rota não encontrada"})
            return
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            tamanho = 0
        if tamanho <= 0 or tamanho > LIMITE_CORPO:
            self._json(400, {"erro": "corpo vazio ou acima do limite de 64 KiB"})
            return
        try:
            dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            self._json(200, core.ilustrar(dados))
        except (ValueError, UnicodeDecodeError) as e:
            mensagem = str(e) if isinstance(e, core.ErroIlustracao) \
                else "JSON inválido no corpo da requisição"
            self._json(400, {"erro": mensagem})


def servir(porta=8300):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 830 Ilustração Editorial em http://127.0.0.1:{porta} "
          "(Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
