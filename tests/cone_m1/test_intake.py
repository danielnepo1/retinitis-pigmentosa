"""Readers, admission rules and network behaviour. No request leaves the test."""

from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import urllib.error

import numpy as np
from scipy import sparse

from retina_cone_m1 import DATA, ROOT, bench, intake, model


def write(root, library, order, duplicate=()):
    """Deposit one synthetic library as filtered and unfiltered 10x matrices."""
    genes = list(library.genes)
    for old, new in duplicate:
        genes[genes.index(old)] = new
    cells = [f"C{i}" for i in range(library.cells.shape[1])]
    names = cells + [f"E{i}" for i in range(library.empty.shape[1])]
    both = sparse.hstack([library.cells, library.empty]).tocsc()[:, order]
    intake.write_mtx(root / "raw", genes, [names[i] for i in order], both)
    intake.write_mtx(root / "called", genes, cells, library.cells)


class Intake(TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        values = bench.settings("base", 0, 99)["WT"] | {"cells": 300}
        self.library, _ = bench.simulate(np.random.default_rng(1), "m1", "WT", values)
        n = self.library.cells.shape[1] + self.library.empty.shape[1]
        self.order = np.random.default_rng(2).permutation(n)

    def sheet(self, accession="GSE888888", alias="PRJNA1", **changes):
        row = dict(animal="m1", arm="WT", filtered="called", unfiltered="raw") | changes
        files = [f for k in ("filtered", "unfiltered") if row[k] for f in intake._files(self.root, row[k])]
        data = dict(accession=accession, aliases=[alias], disease_genes=[], libraries=[row],
                    sha256={str(f.relative_to(self.root)): intake._sha256(f) for f in files})
        (self.root / "cohort.json").write_text(json.dumps(data))
        return self.root / "cohort.json"

    def test_round_trip_keeps_every_count(self):
        write(self.root, self.library, self.order)
        kind, _, (got,) = intake.load(self.sheet())
        self.assertEqual((kind, got.genes, got.arm), ("confirmatory", self.library.genes, "WT"))
        self.assertEqual(got.cells.sum(), self.library.cells.sum())
        self.assertEqual(got.empty.sum(), self.library.empty.sum())
        self.assertEqual(sorted(np.asarray(got.cells.sum(axis=0)).ravel()),
                         sorted(np.asarray(self.library.cells.sum(axis=0)).ravel()))

    def test_without_filtered_matrix_the_umi_floor_calls_cells(self):
        write(self.root, self.library, self.order)
        _, _, (got,) = intake.load(self.sheet(filtered=None))
        self.assertGreaterEqual(np.asarray(got.cells.sum(axis=0)).min(), 500)
        self.assertLess(np.asarray(got.empty.sum(axis=0)).max(), 500)

    def test_changed_file_is_refused(self):
        write(self.root, self.library, self.order)
        path = self.sheet()
        (self.root / "raw/barcodes.tsv.gz").write_bytes(b"x")
        with self.assertRaisesRegex(model.Blocked, "CHECKSUM"):
            intake.load(path)

    def test_repeated_filler_keeps_its_identifier_and_repeated_outcome_blocks(self):
        write(self.root, self.library, self.order, [("Filler001", "Filler002")])
        _, _, (got,) = intake.load(self.sheet())
        self.assertEqual(len(set(got.genes)), len(got.genes))
        with TemporaryDirectory() as other:
            self.root = Path(other).resolve()
            write(self.root, self.library, self.order, [("Filler001", "Gnat2")])
            with self.assertRaisesRegex(model.Blocked, "GENE_IDENTITY"):
                intake.load(self.sheet())

    def test_admission(self):
        self.assertEqual(intake.admit("GSE888888", ["PRJNA1"]), "confirmatory")
        for accession in ("GSE161622", "GSE97534", "GSE254669", "GSE186612"):
            with self.assertRaisesRegex(model.Blocked, "NOT_ELIGIBLE"):
                intake.admit(accession, ["PRJNA1"])
        with self.assertRaisesRegex(model.Blocked, "EXPOSED_COHORT"):
            intake.admit("GSE183206", ["PRJNA1"])
        self.assertEqual(intake.admit("GSE183206", ["PRJNA1"], post_hoc=True), "post_hoc")
        with self.assertRaisesRegex(model.Blocked, "EXPOSED_COHORT"):  # Opened in phase 5, not in Cycle 3.
            intake.admit("GSE290239", ["PRJNA1"])
        with self.assertRaisesRegex(model.Blocked, "EXPOSED_COHORT"):  # A new series with an excluded project.
            intake.admit("GSE888888", ["PRJNA563908"])
        write(self.root, self.library, self.order)
        with self.assertRaisesRegex(model.Blocked, "ALIAS_NOT_RESOLVED"):
            intake.load(self.sheet(alias="GSE888888"))
        with self.assertRaisesRegex(model.Blocked, "ACCESSION"):
            intake.admit("../GSE1")

    def test_design_drops_everything_that_can_carry_a_result(self):
        text = ("!Series_title = Gnat2 falls\n!Series_summary = result\n!Series_overall_design = result\n"
                "!Sample_title = WT 1\n!Sample_library_strategy = RNA-Seq\n")
        self.assertEqual(intake.design(text), {"Sample_title": ["WT 1"], "Sample_library_strategy": ["RNA-Seq"]})

    def test_network_failure_is_reported_and_never_filled(self):
        error = urllib.error.URLError("Tunnel connection failed: 403 Forbidden")
        with patch.object(intake.urllib.request, "urlopen", side_effect=error):
            out = intake.screen("GSE97534")
            self.assertEqual(out["status"], "BLOCKED")
            self.assertIn("403", out["error"])
            self.assertNotIn("design", out)
            with self.assertRaises(OSError):
                intake.fetch("GSE888888", "PRJNA1", self.root / "new")

    def test_fetch_stays_outside_the_repository(self):
        with patch.object(intake.urllib.request, "urlopen", side_effect=AssertionError("request sent")):
            with self.assertRaisesRegex(model.Blocked, "OUTSIDE_REPOSITORY_ONLY"):
                intake.fetch("GSE888888", "PRJNA1", ROOT / "data/new")
            with self.assertRaisesRegex(model.Blocked, "NOT_ELIGIBLE"):
                intake.fetch("GSE161622", "PRJNA1", self.root / "new")
            with self.assertRaisesRegex(model.Blocked, "ALIAS_NOT_RESOLVED"):
                intake.fetch("GSE888888", "unknown", self.root / "new")
            with self.assertRaisesRegex(model.Blocked, "EXPOSED_COHORT"):
                intake.fetch("GSE888888", "PRJNA563908", self.root / "new")
            with self.assertRaisesRegex(model.Blocked, "SOURCE"):
                intake._open("https://example.org/geo/")

    def test_screen_lists_the_four_candidates_with_a_reason(self):
        record = json.loads((DATA / "cohorts.json").read_bytes())
        self.assertEqual([x["accession"] for x in record["screened"]],
                         ["GSE161622", "GSE97534", "GSE254669", "GSE186612"])
        self.assertTrue(all(x["reasons"] and x["paper"].startswith("10.") for x in record["screened"]))
        self.assertEqual((record["eligible"], record["geo_record_read"]), ([], False))
        self.assertEqual(replace(self.library, arm="RP").arm, "RP")
