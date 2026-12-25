"""Sirve el juego en http://localhost:4600 sin que el navegador se quede con archivos viejos."""
import functools, http.server, pathlib


class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, *a):
        pass


raiz = pathlib.Path(__file__).resolve().parent.parent
http.server.ThreadingHTTPServer(('127.0.0.1', 4600), functools.partial(H, directory=raiz)).serve_forever()
