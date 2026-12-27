"""Checks for the English teaching materials. No individual test records."""

from base64 import b64encode
import csv
import hashlib
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import unittest

from retina_discovery.revision import GUIDE_ASSETS, updates
from retina_matrix.server import Handler
from scripts.consultation_export import build, WEB, PAGES

ROOT = Path(__file__).resolve().parents[2]


class Quiet(Handler):
    def log_request(self, *args):
        pass


class GuideServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
        cls.http.auth = b"Basic " + b64encode(b"local:unit-test")
        cls.http.store = cls.http.suite = None
        Thread(target=cls.http.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()

    def request(self, resource, auth=True):
        client = HTTPConnection("127.0.0.1", self.http.server_port, timeout=4)
        try:
            headers = {"Authorization": self.http.auth.decode()} if auth else {}
            client.request("GET", resource, headers=headers)
            response = client.getresponse()
            return response.status, response.headers.get_content_type(), response.read()
        finally:
            client.close()

    def test_assets_are_authenticated_and_match_the_edition(self):
        current = updates()
        for filename in sorted(GUIDE_ASSETS):
            path = "/matrix/" + filename
            with self.subTest(name=filename):
                self.assertEqual(self.request(path, False)[0], 401)
                status, mime, body = self.request(path)
                self.assertEqual(status, 200)
                self.assertEqual(current["retina_matrix/web/" + filename], hashlib.sha256(body).hexdigest())
                if filename.endswith(".mp3"):
                    self.assertEqual(mime, "audio/mpeg")
                if filename.endswith(".webp"):
                    self.assertEqual(mime, "image/webp")

    def test_guide_path_is_an_exact_allowlist(self):
        for name in ("learn-test.js", "../server.py", "learn.css/../index.html",
                     "learn.js.old", "learn%2Ejs", "learn-home.mp3.bak"):
            self.assertEqual(self.request("/matrix/" + name)[0], 404)


class Education(unittest.TestCase):
    def test_print_and_audio_have_offline_sources(self):
        page = build()
        self.assertIn("data-portable", page)
        self.assertNotIn('src="/matrix/app.js"', page)
        self.assertNotIn("preview.chatgpt.site", page)
        self.assertIn("default-src 'none'", page)
        for key in PAGES:
            clip = (WEB / f"learn-{key}.mp3").read_bytes()
            self.assertIn(b64encode(clip).decode(), page)
        self.assertIn("Print handout", page)
        self.assertIn("Transcript", page)

    def test_treatment_examples_trace_to_distinct_trial_records(self):
        content = (WEB / "learn-content.js").read_text()
        with (ROOT / "data/evidence.csv").open() as f:
            records = {row["id"]: row for row in csv.DictReader(f)}
        for code in ("E01", "E04"):
            row = records[code]
            for label in ("topic", "pmid", "nct"):
                self.assertIn(row[label], content)
            self.assertIn('id: "' + code + '"', content)
        self.assertIn("was not met", content)
        self.assertIn("0.72 to 2.41", content)
        self.assertIn("1.6", records["E01"]["finding"])
        with (ROOT / "data/values_by_group.csv").open() as f:
            groups = [r for r in csv.DictReader(f)
                      if r["nct"] == records["E04"]["nct"] and r["number"] == "3"]
        self.assertEqual(len(groups), 3)
        denominator = 0
        for group in groups:
            n = int(group["denominator"].split()[0])
            denominator += n
            num = round(float(group["value"]) * n / 100)
            self.assertIn(f"{num}/{n} ({group['value']}%)", content)
        self.assertIn(f"{denominator} had results", content)
