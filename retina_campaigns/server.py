"""v2 console and compatibility with frozen bench in /v1."""

import base64
import hmac
import json
import mimetypes
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from http.server import ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from retina_lab.server import Handler as Legacy
from retina_lab.equipment.archive import CATALOG
from . import VERSION
from .archive import package
from .design import MISSIONS, POLICIES, NAMES, settings
from .evidence import assess, library, regions
from .research import compare

WEB = Path(__file__).parent / "web"


class Handler(Legacy):
    def authorized(self):
        auth = self.server.auth
        if not auth or hmac.compare_digest(self.headers.get("Authorization", "").encode(), auth):
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Retina Lab"')
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def request_data(self):
        size = int(self.headers.get("Content-Length", "0"))
        if (
            not 0 < size <= 32768
            or self.headers.get("X-Retina") != "2"
            or self.headers.get_content_type() != "application/json"
        ):
            raise ValueError("Invalid request.")
        obj = json.loads(self.rfile.read(size))
        if not isinstance(obj, dict):
            raise ValueError("JSON object expected.")
        return obj

    def do_GET(self):
        if not self.authorized():
            return
        store = self.server.store
        u = urlsplit(self.path)
        route = u.path
        try:
            if route == "/":
                return self.send((WEB / "index.html").read_bytes(), "text/html; charset=utf-8")
            if route == "/v1":
                self.path = "/index.html"
                return super().do_GET()
            if route.startswith("/studio/"):
                name = route[8:]
                if name in {f.name for f in WEB.iterdir() if f.is_file()}:
                    return self.send((WEB / name).read_bytes(), mimetypes.guess_type(name)[0])
            if route == "/v2/status":
                beat = store.heartbeat()
                return self.send(
                    dict(
                        version=VERSION,
                        campaigns=store.listing(),
                        online=bool(beat and time.time() - beat["at"] < 12),
                    )
                )
            if route == "/v2/config":
                return self.send(
                    dict(
                        missions={
                            k: dict(title=v[0], question=v[1], defaults=settings({"mission": k}))
                            for k, v in MISSIONS.items()
                        },
                        policies=POLICIES,
                        names=NAMES,
                        regions=regions(),
                        instruments=[d.capabilities() for d in CATALOG.values()],
                    )
                )
            if route == "/v2/instruments/rho":
                from .instruments import audit

                return self.send(audit())
            if route == "/v2/library":
                return self.send(library(parse_qs(u.query).get("q", [""])[0]))
            if re.fullmatch("/v2/evidence/[ABCD]", route):
                return self.send(assess(route[-1]))
            if re.fullmatch("/v2/campaigns/[a-f0-9]{32}", route):
                return self.send(store.get(route.split("/")[-1]))
            if re.fullmatch(r"/v2/export/[a-f0-9]{32}\.zip", route):
                return self.send(package(store, route.split("/")[-1][:-4]), "application/zip")
            return super().do_GET()
        except (ValueError, KeyError, TypeError, OSError, ArithmeticError) as e:
            self.send({"error": str(e)}, status=400)

    def do_POST(self):
        if not self.authorized():
            return
        if self.headers.get("Sec-Fetch-Site") == "cross-site":
            return self.send({"error": "Origem não permitida."}, status=403)
        if self.path.startswith("/api/"):
            return super().do_POST()
        store = self.server.store
        try:
            data = self.request_data()
            if self.path == "/v2/campaigns":
                return self.send(dict(id=store.create(data)), status=201)
            if self.path == "/v2/series":
                return self.send(
                    dict(id=store.create(data["plan"], cycles=data["cycles"], hours=data["hours"])),
                    status=201,
                )
            if re.fullmatch("/v2/series/[a-f0-9]{32}/cancel", self.path):
                return self.send(dict(cancelled=store.cancel_series(self.path.split("/")[3])))
            if self.path == "/v2/compare":
                if (
                    not isinstance(data.get("ids"), list)
                    or not 2 <= len(data["ids"]) <= 3
                    or any(not isinstance(i, str) for i in data["ids"])
                ):
                    raise ValueError("Compare two or three campaigns.")
                return self.send(compare([store.get(i) for i in data["ids"]]))
            match = re.fullmatch(
                "/v2/campaigns/([a-f0-9]{32})/(pause|resume|cancel|replay|review)", self.path
            )
            if not match:
                raise ValueError("Unknown action.")
            uid, act = match.groups()
            if act == "replay":
                uid = store.create(store.get(uid)["plan"], parent=uid)
            elif act == "review":
                if data["stage"] not in ("approved", "rejected"):
                    raise ValueError("The technical opinion is registered by the reviewer at CLI.")
                store.review(uid, data["proposal"], data["stage"], data["actor"], data["note"])
            else:
                store.command(uid, act)
            return self.send({"id": uid})
        except (ValueError, KeyError, TypeError, OSError, ArithmeticError, RecursionError) as e:
            self.send({"error": str(e)}, status=400)


def serve(store, host, port, external_worker=False, private_preview=False):
    credentials = os.environ.get("RETINA_AUTH")
    if credentials and (":" not in credentials or len(credentials.split(":", 1)[1]) < 16):
        raise ValueError("RETINA_AUTH requires user and password of at least 16 characters.")
    if host not in ("127.0.0.1", "localhost") and not credentials and not private_preview:
        raise ValueError("Requires RETINA_AUTH or an authenticated private preview.")
    with ThreadingHTTPServer((host, port), Handler) as srv:
        srv.store = store
        srv.auth = b"Basic " + base64.b64encode(credentials.encode()) if credentials else None
        child = None
        if not external_worker:
            env = {k: v for k, v in os.environ.items() if k != "RETINA_AUTH"}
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
                env=env,
            )
        try:
            srv.serve_forever()
        finally:
            if child:
                child.terminate()
                child.wait()
