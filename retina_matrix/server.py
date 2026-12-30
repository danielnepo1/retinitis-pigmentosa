"""The blind appraiser is a separate CLI, without Web access."""

from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from hashlib import sha256
from http.server import ThreadingHTTPServer
import mimetypes
import os
import re
import subprocess
import sys
from threading import Lock
from urllib.parse import urlsplit

from retina_campaigns.server import Handler as Campaigns, WEB as STUDIO
from retina_discovery.revision import GUIDE_ASSETS
from . import ROOT, VERSION
from . import release

WEB = ROOT / "retina_matrix/web"
ORIGINS_PANEL = "manifests/origins/dashboard.json"


class Suite:
    def __init__(self, sources):
        self.scans = release.Scans(sources)
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.lock = Lock()
        self.latest = {}
        self.cached = lru_cache(maxsize=8)(self.scans.view)

    def read(self, code, auto):
        with self.lock:
            return self.cached(code, auto)

    def run(self, key):
        with self.lock:
            if any(not f.done() for f in self.latest.values()):
                raise ValueError("There's already a recalculation in progress.")
            if key not in release.KEYS or not self.scans.sources.available(key):
                raise ValueError("Font unavailable.")
            self.latest[key] = self.pool.submit(release.reproduce, key, self.scans.sources)

    def status(self):
        with self.lock:
            states = {}
            for k, f in self.latest.items():
                if not f.done():
                    states[k] = "RUNNING"
                elif f.exception():
                    states[k] = "FAIL"
                else:
                    states[k] = "PASS"
        return dict(
            version=VERSION,
            volumes=self.scans.volumes,
            images=bool(self.scans.images),
            available=[k for k in release.KEYS if self.scans.sources.available(k)],
            jobs=states,
        )


class Handler(Campaigns):
    def log_request(self, code="-", size="-"):
        # Do not persist test URLs, even in local access logs.
        if not self.path.startswith(("/v3/scan/", "/v3/volume/")):
            super().log_request(code, size)

    def do_GET(self):
        if not self.authorized():
            return
        route = urlsplit(self.path).path
        suite = self.server.suite
        try:
            if route == "/":
                return self.send((WEB / "index.html").read_bytes(), "text/html; charset=utf-8")
            if route.startswith("/matrix/") and route[8:] in GUIDE_ASSETS:
                file = WEB / route[8:]
                if file.resolve() != file:
                    raise ValueError("Invalid guide asset.")
                return self.send(file.read_bytes(), mimetypes.guess_type(file.name)[0])
            if route == "/v2":
                return self.send((STUDIO / "index.html").read_bytes(), "text/html; charset=utf-8")
            if route in (
                "/matrix/app.js",
                "/matrix/volume.js",
                "/matrix/scientist.js",
                "/matrix/discovery.js",
                "/matrix/observatory.js",
                "/matrix/observatory.css",
                "/matrix/style.css",
            ):
                return self.send(
                    (WEB / route.split("/")[-1]).read_bytes(), mimetypes.guess_type(route)[0]
                )
            guide = re.fullmatch(r"/matrix/guide/(AUDIT|CATALOG|ENERGY|ERG|OCT|PROGRESSION|RHO|SCIENTIST_V4|TISSUE|VALIDATION)\.md", route)
            if guide:
                path = ROOT / "docs/matrix" / (guide[1] + ".md")
                if path.resolve() != path:
                    raise ValueError("Invalid guide path.")
                return self.send(path.read_bytes(), "text/plain; charset=utf-8")
            if route == "/v4/studies":
                from .scientist import list_studies

                return self.send(
                    {
                        "published": list_studies(ROOT / "manifests/matrix/studies"),
                        "local": list_studies(self.server.store.path / "scientist"),
                    }
                )
            if route == "/v4/observatory":
                from retina_discovery.observatory import atlas

                # Already English. Never translate publication titles or identifiers.
                return self.send(atlas(), "application/json; charset=utf-8")
            if route == "/v4/discovery":
                from retina_discovery.catalog import panel

                # Serve the published dossier only. Recheck files even on a warm server.
                release.integrity()
                return self.send(panel())
            if route == "/v4/origins":
                expected = release.index()["files"][ORIGINS_PANEL]
                path = ROOT / ORIGINS_PANEL
                if path.resolve() != path:
                    raise ValueError("Panel off the catalog.")
                raw = path.read_bytes()
                if sha256(raw).hexdigest() != expected:
                    raise ValueError("Panel's altered.")
                # Older clients rely on the original card keys.
                if self.headers.get("X-Retina-English") != "schema-1":
                    import json
                    from retina_english import catalog
                    payload = json.loads(raw)
                    keys = catalog("fields")
                    aliases = {keys[k]: k for k in ("pergunta", "nivel", "favor", "contra",
                                                    "falta", "resultado", "hipoteses", "proxima")}
                    if any("question" in c for c in payload["campaigns"]):
                        return self.send({"campaigns": [
                            {aliases.get(k, k): v for k, v in c.items()} for c in payload["campaigns"]
                        ]})
                return self.send(raw)
            if route == "/v3/status":
                return self.send(suite.status())
            if route == "/v3/manifest":
                return self.send(release.index())
            if route.startswith("/v3/report/"):
                return self.send(release.published(route.removeprefix("/v3/report/")))
            m = re.fullmatch("/v3/volume/(V[0-9]{2})/(manual|auto|paired)", route)
            if m:
                return self.send(suite.read(m[1], m[2]))
            m = re.fullmatch(r"/v3/scan/(V[0-9]{2})/([0-9]{1,2})\.png", route)
            if m:
                return self.send(suite.scans.frame(m[1], int(m[2])), "image/png")
            return super().do_GET()
        except (OSError, ValueError, TypeError, KeyError, IndexError):
            self.send(dict(error="Missing data or unconfirmed integrity."), status=400)

    def do_POST(self):
        if not self.authorized():
            return
        if self.path.startswith("/v4/"):
            return self.send({"error": "Estudos disponíveis somente para leitura."}, status=405)
        if not self.path.startswith("/v3/"):
            return super().do_POST()
        if self.headers.get("Sec-Fetch-Site") == "cross-site" or self.headers.get("X-Retina") != "3":
            return self.send(dict(error="Origin not allowed."), status=403)
        try:
            m = re.fullmatch("/v3/reproduce/([a-z_]+)", self.path)
            if not m:
                raise ValueError("Operation unknown.")
            self.server.suite.run(m[1])
            self.send(dict(key=m[1]), status=202)
        except ValueError as err:
            self.send(dict(error=str(err)), status=400)


def serve(store, sources, host, port, external_worker=False, private_preview=False):
    credentials = os.environ.get("RETINA_AUTH")
    if credentials and (
        ":" not in credentials
        or len(credentials.split(":", 1)[1]) < 16
        or not credentials.split(":")[0]
    ):
        raise ValueError("RETINA_AUTH requires user and password of at least 16 characters.")
    if host not in ("127.0.0.1", "localhost") and not credentials and not private_preview:
        raise ValueError("Requires RETINA_AUTH or private prior authenticated.")
    release.integrity()
    with ThreadingHTTPServer((host, port), Handler) as srv:
        srv.store = store
        srv.auth = b"Basic " + b64encode(credentials.encode()) if credentials else None
        srv.suite = Suite(sources)
        child = None
        if not external_worker:
            child = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "retina_campaigns",
                    "--home",
                    str(store.path),
                    "worker",
                    "--parent",
                    str(os.getpid()),
                ],
                env={k: v for k, v in os.environ.items() if k != "RETINA_AUTH"},
            )
        try:
            srv.serve_forever()
        finally:
            srv.suite.pool.shutdown()
            if child:
                child.terminate()
                child.wait()
