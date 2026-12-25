"""Local researcher Bench. No external URLs or direct editing of results."""

import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from retina_lab import ROOT, VERSION
from retina_lab.analysis.planner import rank, WEIGHTS
from retina_lab.core import scheduler as s
from retina_lab.core.experiment import template
from retina_lab.core.identity import encode, BASE
from retina_lab.evidence.registry import analyze, index, CATALOG, LINES

ASSETS = ROOT / "retina_lab/dashboard"


def catalog():
    return dict(
        lines=LINES,
        protocols={k: template(k) for k in LINES},
        instruments=[i.capabilities() for i in CATALOG.values()],
        planner=rank(),
        weights=WEIGHTS,
        version=VERSION,
        base=BASE,
        ledger=index(),
        history=s.history(),
    )


class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime="application/json", status=200):
        edition = self.headers.get("X-Retina-English")
        if edition in ("1", "schema-1") and mime == "application/json":
            from retina_english import english
            if isinstance(data, bytes):
                data = json.loads(data)
            data = english(data, schema=edition == "schema-1")
        if not isinstance(data, bytes):
            data = encode(data)
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'",
        )
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        try:
            if path == "/api":
                return self.send(catalog())
            if path == "/api/history":
                return self.send(s.history())
            if path.startswith("/api/result/"):
                return self.send(s.read(path[12:]))
            if path.startswith("/api/export/"):
                return self.send(s.package(path[12:].removesuffix(".zip")), "application/zip")
            if path.startswith("/api/evidence/") and path[14:] in LINES:
                return self.send(analyze(path[14:]))
            name = path[1:] or "index.html"
            if name in {p.name for p in ASSETS.iterdir() if p.is_file()}:
                return self.send((ASSETS / name).read_bytes(), mimetypes.guess_type(name)[0])
            self.send({"error": "Página ausente"}, status=404)
        except (ValueError, OSError, ArithmeticError, KeyError) as e:
            self.send({"error": str(e)}, status=400)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            if (
                self.headers.get("Content-Type") != "application/json"
                or not 0 < length <= 65536
                or self.headers.get("Sec-Fetch-Site") == "cross-site"
            ):
                raise ValueError("Invalid Request")
            data = json.loads(self.rfile.read(length))
            if self.path == "/api/run":
                return self.send(s.run(data))
            if self.path == "/api/replay":
                return self.send(s.replay(data["id"]))
            if self.path == "/api/compare":
                return self.send(s.compare(s.read(data["a"]), s.read(data["b"])))
            self.send({"error": "Operação desconhecida"}, status=404)
        except (ValueError, TypeError, OSError, ArithmeticError, KeyError, RecursionError) as e:
            self.send({"error": str(e)}, status=400)


def serve(host, port):
    with ThreadingHTTPServer((host, port), Handler) as server:
        server.serve_forever()
