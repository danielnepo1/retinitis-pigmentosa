"""A Web só lê resumos. Nem a consulta nem uma requisição de escrita abrem o cego."""

import json
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from types import SimpleNamespace

from retina_matrix import DATA
from retina_matrix.scientist import design_study, list_studies, preregister, run_study
from retina_matrix.server import Handler


class ScientistWebTest(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        server = self.enterContext(ThreadingHTTPServer(("127.0.0.1", 0), Handler))
        server.store = SimpleNamespace(path=Path(folder))
        server.suite = None
        server.auth = b"Basic dGVzdGU6dGVzdGU="
        self.home = server.store.path / "scientist"
        self.address = server.server_address
        worker = Thread(target=server.serve_forever, args=(0.02,))
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)

    def request(self, status=200, route="/v4/studies", method="GET", auth=True):
        conn = HTTPConnection(*self.address, timeout=10)
        try:
            headers = {"Authorization": "Basic dGVzdGU6dGVzdGU="} if auth else {}
            conn.request(method, route, headers=headers)
            resp = conn.getresponse()
            body = resp.read()
            self.assertEqual(resp.status, status)
            if status == 200:
                self.assertEqual(resp.getheader("Cache-Control"), "no-store")
                self.assertIn("default-src 'self'", resp.getheader("Content-Security-Policy"))
            return body
        finally:
            conn.close()

    def test_read_only_authenticated_summaries(self):
        self.request(401, auth=False)
        self.request(401, route="/matrix/scientist.js", auth=False)
        self.request(401, method="POST", auth=False)
        self.request(404, route="/v4/studies/raw")
        self.request(405, method="POST")
        payload = json.loads(self.request())
        self.assertEqual(payload["local"], [])
        self.assertEqual(payload["published"], list_studies(DATA / "studies"))
        self.assertGreaterEqual(len(payload["published"]), 3)
        evaluated = [s["analysis"] for s in payload["published"] if s["analysis"]]
        self.assertIn("REFUTADO", {a["verdict"] for a in evaluated})

    def test_blindness_survives_inspection(self):
        spec = design_study("teste-ui", seed=801, model="rho", factor="chaperone")
        preregister(self.home, spec)
        local = json.loads(self.request())["local"]
        self.assertEqual(local[0]["status"], "PREREGISTERED")
        run_study(self.home, "teste-ui")
        before = list_studies(self.home)
        self.assertEqual(before[0]["status"], "BLINDED")
        self.assertTrue(before[0]["blinded"])
        self.assertIsNone(before[0]["analysis"])
        self.request(405, route="/v4/evaluate", method="POST")
        raw = self.request()
        self.assertEqual(json.loads(raw)["local"], before)
        self.assertNotRegex(raw, rb'"(?:readings|animal|allocation|truth)"\s*:')
        self.assertEqual(list_studies(self.home), before)
