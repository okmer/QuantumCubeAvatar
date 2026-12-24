"""Serves quantum-cube.html and forwards /v1 and /health to the local model server.

Same origin for page and API, so the model server needs no CORS setting. Listens on this PC only,
unless started with --lan, which also serves other devices on the network (plain http, not encrypted).
The API key is typed into the page and passed through; it is not stored here.

    python quantum-cube-server.py [--lan] [--port 8123] [--backend 127.0.0.1:8080]
"""
import argparse
import http.client
import ipaddress
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = Path(__file__).with_name("quantum-cube.html")
MAX_BODY = 40 * 1024 * 1024


class Handler(BaseHTTPRequestHandler):
    backend = "127.0.0.1:8080"
    lan = False

    def _allowed(self):
        # refuse foreign host names (DNS rebinding) and requests made by other web sites
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        host = (self.headers.get("Host") or "").lower()
        if self.lan:
            name = socket.gethostname().lower()
            hosts |= {f"{name}:{port}", f"{name}.local:{port}"}
            # an address typed as numbers cannot be a rebound host name
            address, _, host_port = host.rpartition(":")
            try:
                ipaddress.IPv4Address(address)
                if host_port == str(port):
                    hosts.add(host)
            except ValueError:
                pass
        origin = self.headers.get("Origin")
        if host in hosts and (origin is None or origin.lower() == f"http://{host}"):
            return True
        self.send_error(403)
        return False

    def do_GET(self):
        if not self._allowed():
            return
        path = self.path.split("?")[0]
        if path in ("/", "/quantum-cube.html"):
            body = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif path in ("/health", "/v1/models"):
            self._forward("GET")
        else:
            self.send_error(404)

    def do_POST(self):
        if not self._allowed():
            return
        if self.path == "/v1/chat/completions":
            self._forward("POST")
        else:
            self.send_error(404)

    def _forward(self, method):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self.send_error(413)
            return
        body = self.rfile.read(length) if length else None
        headers = {k: self.headers[k] for k in ("Content-Type", "Authorization") if self.headers.get(k)}
        connection = http.client.HTTPConnection(self.backend, timeout=900)
        try:
            try:
                connection.request(method, self.path, body, headers)
                response = connection.getresponse()
            except OSError:
                self.send_error(502, "Model server is not reachable")
                return
            self.send_response(response.status)
            self.send_header("Content-Type", response.headers.get("Content-Type", "application/json"))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            while chunk := response.read1(65536):
                self.wfile.write(chunk)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionError):
            pass  # the page stopped the reply
        finally:
            connection.close()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8123)
    parser.add_argument("--backend", default=Handler.backend)
    parser.add_argument("--lan", action="store_true", help="also serve other devices on the network")
    args = parser.parse_args()
    Handler.backend = args.backend
    Handler.lan = args.lan
    server = ThreadingHTTPServer(("0.0.0.0" if args.lan else "127.0.0.1", args.port), Handler)
    print(f"Quantum Cube: http://127.0.0.1:{args.port}   (model server: {args.backend})")
    if args.lan:
        for address in socket.gethostbyname_ex(socket.gethostname())[2]:
            if not address.startswith(("127.", "169.254.")):
                print(f"Other devices: http://{address}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
