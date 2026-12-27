"""No ingestion, private outcomes or state-changing actions on Discovery's HTTP route."""

from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
from threading import Thread
from unittest import TestCase
from unittest.mock import patch

from retina_matrix import server
from retina_discovery.catalog import panel


class Panel(TestCase):
    def test_verified_public_response(self):
        srv = self.enterContext(ThreadingHTTPServer(("127.0.0.1", 0), server.Handler))
        srv.suite = None
        srv.auth = b"Basic dGVzdDp0ZXN0"
        thread = Thread(target=srv.serve_forever, kwargs=dict(poll_interval=.02))
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(srv.shutdown)

        def request(method="GET", auth=True):
            conn = HTTPConnection(*srv.server_address, timeout=10)
            headers = {"X-Retina-English": "1"}
            if auth:
                headers["Authorization"] = srv.auth.decode()
            try:
                conn.request(method, "/v4/discovery", headers=headers)
                response = conn.getresponse()
                return response.status, response.read()
            finally:
                conn.close()

        self.assertEqual(request(auth=False)[0], 401)
        self.assertEqual(request("POST")[0], 405)
        status, raw = request()
        self.assertEqual(status, 200)
        data = json.loads(raw)
        self.assertEqual(data, panel())
        self.assertNotIn("ratios", data)
        self.assertEqual(data["studies"]["D01"]["status"], data["result"]["verdict"])
        self.assertFalse(data["result"]["eligible"])
        self.assertEqual(len(data["questions"]), 16)
        with patch.object(server.release, "integrity", side_effect=ValueError("change")):
            self.assertEqual(request()[0], 400)
