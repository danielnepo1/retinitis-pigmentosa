"""HTTP integration in loopback. Each edition uses its own folder, password and port."""

from base64 import b64encode
from contextlib import contextmanager
from hashlib import sha256
from http.client import HTTPConnection
from io import BytesIO
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
import time
import unittest
from zipfile import ZipFile

from retina_matrix import ROOT, VERSION

LOCAL = {"rho", "energy", "tissue", "progression"}
EXTERNAL = {"oct", "oct_auto", "erg"}
SOURCES = {"OCT5K_ZIP": "--oct-zip", "RASTI_ROOT": "--originals", "ERG_FILE": "--erg-file"}


@contextmanager
def server(originals):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        host, port = sock.getsockname()
    credentials = "bancada:" + secrets.token_hex(16)
    basic = "Basic " + b64encode(credentials.encode()).decode()
    env = {k: v for k, v in os.environ.items() if k not in SOURCES}
    env.update(RETINA_AUTH=credentials, PYTHONDONTWRITEBYTECODE="1")

    def request(route, *, method="GET", status=200, auth=basic, headers=None, body=None):
        fields = {"Authorization": auth} if auth else {}
        fields.update(headers or {})
        conn = HTTPConnection(host, port, timeout=60)
        try:
            conn.request(method, route, headers=fields, body=body)
            reply = conn.getresponse()
            raw = reply.read()
            if reply.status != status:
                raise AssertionError(
                    f"{method} {route} → {reply.status}, esperado {status}. {raw[:200]!r}"
                )
            if credentials.encode() in raw or basic.encode() in raw:
                raise AssertionError("Credential exposed in the answer.")
            return reply.headers, raw
        finally:
            conn.close()

    with TemporaryDirectory() as folder, TemporaryFile() as log:
        args = [
            sys.executable,
            "-m",
            "retina_matrix",
            "serve",
            "--home",
            folder,
            "--host",
            host,
            "--port",
            str(port),
        ]
        if originals:
            for variable, flag in SOURCES.items():
                args.extend([flag, str(Path(os.environ[variable]).resolve())])
        with subprocess.Popen(
            args, cwd=ROOT, env=env, stdout=log, stderr=log, start_new_session=True
        ) as process:
            try:
                deadline = time.monotonic() + 45
                while process.poll() is None and time.monotonic() < deadline:
                    try:
                        if json.loads(request("/v2/status")[1])["online"]:
                            break
                    except OSError:
                        pass
                    time.sleep(0.1)
                else:
                    log.seek(0)
                    raise RuntimeError("Server or executable unavailable\n" + log.read().decode())
                yield request
            finally:
                if process.poll() is None:
                    os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=10)


class Client(unittest.TestCase):
    originals = False

    @classmethod
    def setUpClass(cls):
        cls.request = staticmethod(cls.enterClassContext(server(cls.originals)))

    def data(self, route, **kwargs):
        headers, raw = self.request(route, **kwargs)
        self.assertEqual(headers.get_content_type(), "application/json")
        return json.loads(raw)

    def poll(self, route, complete):
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            result = self.data(route)
            if complete(result):
                return result
            time.sleep(0.1)
        self.fail("Tempo esgotado em " + route)

    def reproduce(self, key):
        route = f"/v3/reproduce/{key}"
        self.request(route, status=404)
        before = self.data(f"/v3/report/{key}")
        accepted = self.data(route, method="POST", status=202, headers={"X-Retina": "3"})
        self.assertEqual(accepted, {"key": key})
        done = self.poll("/v3/status", lambda s: s["jobs"][key] != "RUNNING")
        self.assertEqual(done["jobs"][key], "PASS")
        self.assertEqual(self.data(f"/v3/report/{key}"), before)

    def check_reports(self):
        manifest = self.data("/v3/manifest")
        self.assertEqual(manifest["version"], VERSION)
        self.assertEqual(set(manifest["reports"]), LOCAL | EXTERNAL)
        for key, expected in manifest["reports"].items():
            with self.subTest(report=key):
                headers, raw = self.request("/v3/report/" + key)
                self.assertEqual(headers["Cache-Control"], "no-store")
                self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
                self.assertIn("default-src 'self'", headers["Content-Security-Policy"])
                self.assertEqual(sha256(raw).hexdigest(), expected)
                self.assertNotRegex(
                    raw,
                    rb'(?i)"(?:subject|patient|participant|donor|eye|visit|sample)_?id"\s*:|sintetico-|\bV\d{2}\b|\.tiff?\b|\.e2e\b|base64,|/workspace/|/tmp/',
                )
                report = json.loads(raw)
                if key == "oct":
                    self.assertEqual(report["view"]["count"], 12)
                if key in {"erg", "progression"}:
                    self.assertEqual(report["clinical_n"], 0)
                if key == "progression":
                    self.assertTrue(report["synthetic"])
                    self.assertEqual(report["status"], "BLOQUEADO POR ACESSO")


class MatrixAPI(Client):
    def test_authentication(self):
        for route in (
            "/",
            "/v1",
            "/v2",
            "/api/evidence/A",
            "/v2/config",
            "/matrix/app.js",
            "/v3/status",
            "/v3/manifest",
            "/v3/report/rho",
            "/v3/volume/V01/manual",
            "/v3/scan/V01/0.png",
            "/v3/reproduce/rho",
        ):
            for auth in (None, "Basic aW52YWxpZG8="):
                with self.subTest(route=route, missing=not auth):
                    method = "POST" if "reproduce" in route else "GET"
                    headers, body = self.request(
                        route, method=method, status=401, auth=auth, headers={"X-Retina": "3"}
                    )
                    self.assertEqual(headers["WWW-Authenticate"], 'Basic realm="Retina Lab"')
                    self.assertEqual(body, b"")

    def test_access_boundaries(self):
        before = self.data("/v3/status")["jobs"]
        for headers in ({}, {"X-Retina": "2"}, {"X-Retina": "3", "Sec-Fetch-Site": "cross-site"}):
            self.request("/v3/reproduce/rho", method="POST", headers=headers, status=403)
        for route in ("/v3/score", "/v3/freeze", "/v3/review", "/v3/audit", "/v3/reproduce/unknown"):
            self.request(route, method="POST", headers={"X-Retina": "3"}, status=400)
            self.request(route, status=404)
        for route in (
            "/v3/report/unknown",
            "/v3/report/../release.json",
            "/v3/volume/V01/manual",
            "/v3/scan/V01/0.png",
        ):
            self.assertEqual(set(self.data(route, status=400)), {"error"})
        self.request("/matrix/../server.py", status=404)
        self.assertEqual(self.data("/v3/status")["jobs"], before)

    def test_without_originals(self):
        state = self.data("/v3/status")
        self.assertEqual(state["version"], VERSION)
        self.assertEqual(state["volumes"], [])
        self.assertFalse(state["images"])
        self.assertEqual(set(state["available"]), LOCAL)
        for key in EXTERNAL:
            self.request("/v3/reproduce/" + key, method="POST", headers={"X-Retina": "3"}, status=400)
        self.check_reports()
        self.reproduce("rho")

    def test_legacy_interfaces_and_worker(self):
        for route, folder in [
            ("/", "retina_matrix/web"),
            ("/v1", "retina_lab/dashboard"),
            ("/v2", "retina_campaigns/web"),
        ]:
            headers, body = self.request(route)
            self.assertEqual(headers.get_content_type(), "text/html")
            self.assertEqual(body, (ROOT / folder / "index.html").read_bytes())
        self.assertEqual(self.data("/api/evidence/A")["mode"], "REANÁLISE")
        self.assertIn("A", self.data("/v2/config")["missions"])
        self.assertEqual(self.data("/v2/status")["campaigns"], [])
        uid = self.data(
            "/v2/campaigns",
            method="POST",
            status=201,
            headers={"X-Retina": "2", "Content-Type": "application/json"},
            body=json.dumps({"mission": "A", "limit": 1, "replicas": 2}),
        )["id"]
        result = self.poll(
            "/v2/campaigns/" + uid, lambda row: row["state"] not in ("running", "queued")
        )
        self.assertEqual(result["state"], "done", result["reason"])
        with ZipFile(BytesIO(self.request("/v2/export/" + uid + ".zip")[1])) as archive:
            self.assertEqual(json.loads(archive.read("campaign.json"))["checksum"], result["checksum"])


@unittest.skipUnless(
    all(os.environ.get(k) for k in SOURCES), "Defina OCT5K_ZIP, RASTI_ROOT e ERG_FILE."
)
class OriginalsAPI(Client):
    originals = True

    def test_local_views(self):
        from PIL import Image

        state = self.data("/v3/status")
        self.assertTrue(state["images"])
        self.assertEqual(state["volumes"], [f"V{i:02}" for i in range(1, 21)])
        self.assertEqual(set(state["available"]), LOCAL | EXTERNAL)
        for mode in ("manual", "auto", "paired"):
            view = self.data("/v3/volume/V01/" + mode)
            self.assertEqual(view["count"], 1)
            self.assertEqual(view["unit"], "px")
            self.assertEqual(view["hidden"], list(range(1, view["cuts"], 2)))
            self.assertEqual(len(view["spline"]), 5 if mode == "manual" else 2)
            self.assertEqual(len(view["error_spline"]), view["cuts"])
        headers, body = self.request("/v3/scan/V01/0.png")
        self.assertEqual(headers.get_content_type(), "image/png")
        with Image.open(BytesIO(body)) as frame:
            frame.load()
            self.assertEqual((frame.format, frame.mode, frame.size), ("PNG", "L", (512, 512)))
            self.assertEqual(frame.info, {})
        for route in ("/v3/volume/V99/auto", "/v3/scan/V01/99.png"):
            self.request(route, status=400)
        self.check_reports()
        self.reproduce("erg")
