from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import requests


class _OkHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        body = b"ok"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def fetch_local_ok() -> str:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _OkHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        port = server.server_address[1]
        response = requests.get(f"http://127.0.0.1:{port}/", timeout=5)
        response.raise_for_status()
        return response.text
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)