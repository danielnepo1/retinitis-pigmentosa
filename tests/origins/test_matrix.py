"""The source panel only serves authenticated and full publication."""

from hashlib import sha256
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from retina_matrix import server as matrix


class OriginsMatrixTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.panel = self.root / "manifests/origins/dashboard.json"
        self.panel.parent.mkdir(parents=True)
        self.raw = '{"campaigns":[{"id":"P1","pergunta":"Investigação?"}]}\n'.encode()
        self.panel.write_bytes(self.raw)
        self.files = {"manifests/origins/dashboard.json": sha256(self.raw).hexdigest()}
        self.enterContext(patch.object(matrix, "ROOT", self.root))
        self.index = self.enterContext(
            patch.object(matrix.release, "index", return_value={"files": self.files})
        )
        server = self.enterContext(ThreadingHTTPServer(("127.0.0.1", 0), matrix.Handler))
        server.store = SimpleNamespace(path=self.root)
        server.suite = None
        server.auth = b"Basic dGVzdGU6dGVzdGU="
        self.address = server.server_address
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)

    def request(self, status, *, route="/v4/origins", method="GET", auth="Basic dGVzdGU6dGVzdGU="):
        conn = HTTPConnection(*self.address, timeout=10)
        try:
            conn.request(method, route, headers={"Authorization": auth} if auth else {})
            resp = conn.getresponse()
            self.assertEqual(resp.status, status)
            return resp.headers, resp.read()
        finally:
            conn.close()

    def test_read_only_authenticated_publication(self):
        for auth in (None, "Basic aW52YWxpZG8="):
            for method in ("GET", "POST"):
                headers, body = self.request(401, auth=auth, method=method)
                self.assertEqual(headers["WWW-Authenticate"], 'Basic realm="Retina Lab"')
                self.assertEqual(body, b"")
        self.request(405, method="POST")
        self.request(404, route="/v4/origins/dashboard.json")
        self.index.assert_not_called()
        headers, body = self.request(200)
        self.assertEqual(headers.get_content_type(), "application/json")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(body, self.raw)
        self.assertEqual(self.panel.read_bytes(), self.raw)

    def test_rejects_changed_or_unlisted_panel(self):
        self.panel.write_bytes(self.raw.rstrip())
        self.assertEqual(set(json.loads(self.request(400)[1])), {"error"})
        self.panel.write_bytes(self.raw)
        self.files.clear()
        self.assertEqual(set(json.loads(self.request(400)[1])), {"error"})

    def test_rejects_file_outside_catalog_path(self):
        other = self.root / "other.json"
        other.write_bytes(self.raw)
        self.panel.unlink()
        self.panel.symlink_to(other)
        self.assertEqual(set(json.loads(self.request(400)[1])), {"error"})
