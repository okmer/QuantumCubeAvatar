"""Serves quantum-cube.html and forwards /v1 and /health to the local model server.

Same origin for page and API, so the model server needs no CORS setting. Listens on this PC only,
unless started with --lan, which also serves other devices on the network (plain http, not encrypted).
The API key is typed into the page and passed through; it is not stored here.

    python quantum-cube-server.py [--lan] [--port 8123] [--backend 127.0.0.1:8080]

For a cloud model the backend is an https address of an OpenAI-compatible API. The key is then read
from a file, so it never reaches the browser:

    python quantum-cube-server.py --port 8124 --model MODEL --key-file gemini.key
        --backend https://generativelanguage.googleapis.com/v1beta/openai
"""
import argparse
import http.client
import ipaddress
import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

PAGE = Path(__file__).with_name("quantum-cube.html")
MAX_BODY = 40 * 1024 * 1024


class Handler(BaseHTTPRequestHandler):
    backend = "127.0.0.1:8080"
    lan = False
    secure = False
    prefix = "/v1"
    model = None
    key = None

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
        elif path == "/v1/models" and self.model:
            body = json.dumps({"data": [{"id": self.model}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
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
        if self.key:
            headers["Authorization"] = f"Bearer {self.key}"
        # some cloud firewalls refuse requests without one
        headers["User-Agent"] = "QuantumCubeAvatar"
        path = self.prefix + self.path[3:] if self.path.startswith("/v1/") else self.path
        if self.secure and body:
            try:
                body = self._for_cloud(body)
            except (ValueError, AttributeError):
                self.send_error(400)
                return
        connect = http.client.HTTPSConnection if self.secure else http.client.HTTPConnection
        connection = connect(self.backend, timeout=900)
        try:
            try:
                connection.request(method, path, body, headers)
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

    def _for_cloud(self, body):
        """Cloud APIs reject the local server's thinking switch; translate it."""
        request = json.loads(body)
        think = request.pop("chat_template_kwargs", {}).get("enable_thinking")
        # other providers differ per model in what they accept, and count max_tokens against rate limits
        if self.backend.endswith("googleapis.com"):
            request["reasoning_effort"] = "high" if think else "low"
            # hidden thinking counts towards the limit
            request["max_tokens"] = 32768 if think else 16384
        if self.model:
            request["model"] = self.model
        return json.dumps(request).encode()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8123)
    parser.add_argument("--backend", default=Handler.backend)
    parser.add_argument("--lan", action="store_true", help="also serve other devices on the network")
    parser.add_argument("--model", help="model to use, for APIs that offer many")
    parser.add_argument("--key-file", help="file holding the API key of an https backend")
    args = parser.parse_args()
    url = urlsplit(args.backend if "://" in args.backend else f"http://{args.backend}")
    Handler.backend = url.netloc
    Handler.secure = url.scheme == "https"
    Handler.prefix = url.path.rstrip("/") or "/v1"
    Handler.model = args.model
    Handler.lan = args.lan
    if args.key_file:
        if not Handler.secure:
            parser.error("--key-file needs an https backend, so the key is not sent unencrypted")
        if args.lan:
            parser.error("--key-file cannot be combined with --lan: other devices could use your key")
        Handler.key = Path(args.key_file).read_text(encoding="utf-8-sig").strip()
        if not Handler.key:
            parser.error(f"{args.key_file} is empty")
    # Windows would otherwise let a second server share the port, and either one could answer
    ThreadingHTTPServer.allow_reuse_address = os.name != "nt"
    try:
        server = ThreadingHTTPServer(("0.0.0.0" if args.lan else "127.0.0.1", args.port), Handler)
    except OSError:
        parser.error(f"port {args.port} is in use. Is the avatar server already running?")
    print(f"Quantum Cube: http://127.0.0.1:{args.port}   (model server: {args.backend})")
    if args.lan:
        for address in socket.gethostbyname_ex(socket.gethostname())[2]:
            if not address.startswith(("127.", "169.254.")):
                print(f"Other devices: http://{address}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
