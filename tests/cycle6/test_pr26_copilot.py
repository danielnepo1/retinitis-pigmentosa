"""Regression tests for the 20 Copilot review comments on PR #26 (C6-REVIEW-PR26/1).

Every test is written to fail against the PR #26 merged baseline (e4ef367) and pass after the versioned fixes.
"""

from fractions import Fraction
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from retina_cycle6 import (
    DATA,
    RESULTS,
    ROOT,
    __main__ as cli,
    artifact_audit,
    atlas,
    audit,
    custody,
    explorer,
    manuscript,
    models,
    novelty,
    records_audit,
    report,
    review,
    sorted_audit,
    strategy,
)


class TestPR26CopilotComments(unittest.TestCase):
    # Comment #1: retina_cycle6/__main__.py:38
    def test_01_audit_profile_defaults_or_blocks_without_matrix(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = mock.MagicMock(inputs=tmp, matrix=None, offline=True, date="2027-01-01", limit=None)
            # Even if audit.run itself is mocked, step("audit") must block before calling it when matrix is absent
            with mock.patch.object(audit, "run", return_value={"status": "PASS"}) as mocked_run:
                with self.assertRaises(FileNotFoundError):
                    cli.step("audit", args)
                mocked_run.assert_not_called()
            # When the default pinned matrix exists under --inputs, step("audit") passes it automatically
            default_matrix = Path(tmp) / "GSE183206" / "GSE183206_aggr_filtered_counts_matrix.h5"
            default_matrix.parent.mkdir(parents=True, exist_ok=True)
            default_matrix.write_bytes(b"placeholder")
            with mock.patch.object(audit, "run", return_value={"status": "PASS"}) as mocked_run:
                cli.step("audit", args)
                mocked_run.assert_called_once()
                self.assertEqual(Path(mocked_run.call_args[0][1]), default_matrix.resolve())

    # Comment #2: retina_cycle6/models.py:452
    def test_02_simulate_limit_does_not_overwrite_recorded_outputs(self):
        bench_path = DATA / "products" / "O04" / "bias_benchmark.csv"
        model_v1 = RESULTS / "C6-MODELS-1.json"
        before_bench = bench_path.read_bytes()
        before_v1 = model_v1.read_bytes()
        try:
            out = models.run(limit=1)
            self.assertEqual(out["state"], "PARTIAL")
            self.assertEqual(bench_path.read_bytes(), before_bench)
            self.assertEqual(model_v1.read_bytes(), before_v1)
            # report.models_pages() must still succeed without KeyError
            report.models_pages()
        finally:
            # restore if the unfixed code mutated them during pre-fix verification
            if bench_path.read_bytes() != before_bench:
                bench_path.write_bytes(before_bench)
            if model_v1.read_bytes() != before_v1:
                model_v1.write_bytes(before_v1)

    # Comment #3: retina_cycle6/records_audit.py:69
    def test_03_records_audit_d03_e4_derives_sign_change_from_record(self):
        real_json = records_audit._json
        def fake_json(rel):
            data = real_json(rel)
            if rel == "docs/discovery/observatory/audit/replay/analysis.json":
                data = json.loads(json.dumps(data))
                # Tamper CP_before and CP_after to have the SAME sign (both positive) -> recorded sign_change is False
                data["d03"]["mixed_edges"][0]["CP_before"] = 0.5
                data["d03"]["mixed_edges"][0]["CP_after"] = 0.4
            return data
        with mock.patch.object(records_audit, "_json", side_effect=fake_json):
            rows, _ = records_audit.d03()
        sign_rows = [r for r in rows if "sign of C - P changes" in r["quantity"]]
        self.assertTrue(any(r["classification"] == "MISMATCH" for r in sign_rows),
                        "Tampering CP_before/CP_after to same sign must cause MISMATCH, not match literal True")

    # Comment #4: retina_cycle6/review.py:160
    def test_04_review_replays_rejects_changed_result_and_labels_not_run(self):
        bad_artifact = {
            "manifests/cycle5/artifact/result.json": {"same_bytes": False, "frozen_sha256": "a", "frozen_lines": 10, "replayed_lines": 10},
            "docs/cycle5/ARTIFACT.md": {"same_bytes": False, "frozen_sha256": "b", "frozen_lines": 530, "replayed_lines": 457},
        }
        with mock.patch.object(review, "replay_artifact", return_value=bad_artifact), \
             mock.patch.object(review, "write_json"):
            with self.assertRaises(review.Mismatch):
                review.replays("/tmp/fake", matrix=None)

        good_artifact = {
            "manifests/cycle5/artifact/result.json": {"same_bytes": True, "frozen_sha256": "a", "frozen_lines": 10, "replayed_lines": 10},
            "docs/cycle5/ARTIFACT.md": {"same_bytes": False, "frozen_sha256": "b", "frozen_lines": 530, "replayed_lines": 457},
        }
        with mock.patch.object(review, "replay_artifact", return_value=good_artifact), \
             mock.patch.object(review, "write_json"):
            out = review.replays("/tmp/fake", matrix=None)
            self.assertIn("NOT_RUN", out["reading"])

    # Comment #5: retina_cycle6/strategy.py:90
    def test_05_g4_check_rejects_substituted_matrix_via_open_pinned(self):
        with tempfile.TemporaryDirectory() as tmp:
            sub = Path(tmp) / "GSE183206"
            sub.mkdir()
            fake_gz = sub / "GSE183206_series_matrix.txt.gz"
            fake_gz.write_bytes(gzip.compress(b"!Sample_supplementary_file_1\tNONE\n"))
            with self.assertRaises(ValueError):
                strategy.g4_check(tmp)

    # Comment #6: retina_cycle6/__main__.py:90
    def test_06_coordinate_returns_blocked_when_step_blocked_and_fail_precedence(self):
        args = mock.MagicMock(profile="audit", products=None, inputs=None, matrix=None, offline=True, date="2027-01-01", limit=None)
        with mock.patch.object(cli, "_digest", return_value={}), \
             mock.patch.object(cli, "step", side_effect=lambda name, a: (_ for _ in ()).throw(FileNotFoundError("no inputs")) if name in ("audit", "panels") else {"status": "PASS", "checks": []}):
            out = cli.coordinate(args)
        self.assertEqual(out["status"], "BLOCKED")

        # FAIL takes precedence over BLOCKED
        def step_fail_and_block(name, a):
            if name == "audit":
                raise FileNotFoundError("no inputs")
            if name == "verify":
                return {"status": "FAIL", "checks": []}
            return {"status": "PASS"}
        with mock.patch.object(cli, "_digest", return_value={}), \
             mock.patch.object(cli, "step", side_effect=step_fail_and_block):
            out2 = cli.coordinate(args)
        self.assertEqual(out2["status"], "FAIL")

    # Comment #7: retina_cycle6/artifact_audit.py:212 & sorted_audit.py:193-194
    def test_07_artifact_and_sorted_audit_detect_rounding_disagreement(self):
        res = artifact_audit._share([1.0, 1.0 - 5e-13], 1.0)
        # Expect near >= 1 and exact rational p != tolerant p
        self.assertGreaterEqual(res[1], 1, "Differences within 1e-12 must not be excluded from near ties")
        self.assertEqual(len(res), 3, "_share must return (p_tolerant, near, p_exact) so rounding disagreements can be classified")
        self.assertEqual(res[0], Fraction(1, 1))
        self.assertEqual(res[2], Fraction(1, 2))

        # sorted_audit._compare must classify as INDETERMINATE_BY_ROUNDING when tolerant and exact p disagree
        rows = []
        rec = {"means": {"case": 1.0, "control": 0.0}, "difference": 1.0, "assignments": 2,
               "smallest_p": "1/2", "p": "1", "p_lower": "1", "p_upper": "1/2"}
        mine = {"means": {"case": 1.0, "control": 0.0}, "difference": 1.0, "assignments": 2,
                "smallest_p": Fraction(1, 2), "p": Fraction(1, 2), "p_lower": Fraction(1, 2), "p_upper": Fraction(1, 2),
                "near_ties": 1, "rounding_disagreement": {"p": True, "p_lower": True, "p_upper": False}}
        sorted_audit._compare(rows, "C5-SORTED/1", "test", rec, mine)
        p_rows = [r for r in rows if r["quantity"].endswith(": p")]
        self.assertEqual(p_rows[0]["classification"], "INDETERMINATE_BY_ROUNDING")

    # Comment #8: retina_cycle6/atlas.py:76-77, 251
    def test_08_atlas_mur05_mur06_not_cell_loss_and_not_body_integrity(self):
        self.assertNotEqual(
            atlas.state_axis("SOMA_COUNT", "cone, cells carrying the PNA label", "density of PNA-positive cone cells"),
            "cell body integrity",
        )
        evs = atlas.events()
        mur_evs = [e for e in evs if "MUR-05" in e["sources"] or "MUR-06" in e["sources"]]
        self.assertEqual(len(mur_evs), 1)
        self.assertNotEqual(mur_evs[0]["event"], "CELL_LOSS")
        self.assertIsNone(mur_evs[0]["last_age_without_change"])

    # Comment #9: retina_cycle6/atlas.py:253
    def test_09_atlas_ros06_has_unknown_last_without_and_zero_before_edges(self):
        evs = atlas.events()
        ros_evs = [e for e in evs if "ROS-06" in e["sources"]]
        self.assertEqual(len(ros_evs), 1)
        self.assertIsNone(ros_evs[0]["last_age_without_change"])
        edges = atlas.edges(evs)
        before_edges = [e for e in edges if e["order"] == "BEFORE"]
        self.assertEqual(len(before_edges), 0)

    # Comment #10: retina_cycle6/audit.py:49
    def test_10_audit_inventory_includes_explorer_template_html(self):
        rel = [p.relative_to(ROOT).as_posix() for p in audit.files()]
        self.assertIn("retina_cycle6/explorer_template.html", rel)

    # Comment #11: retina_cycle6/audit.py:87, 124
    def test_11_protected_changes_uses_merge_base_and_null_terminated_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            def git(*cmd):
                return subprocess.run(["git", "-C", str(repo), *cmd], check=True, capture_output=True, text=True)
            git("init", "-b", "main")
            git("config", "user.email", "test@example.com")
            git("config", "user.name", "Test")
            (repo / "data").mkdir()
            (repo / "data" / "protected.txt").write_text("v1\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "init")
            # Create origin/main ref at main
            git("update-ref", "refs/remotes/origin/main", "HEAD")
            # Branch off
            git("checkout", "-b", "feature")
            (repo / "feature.txt").write_text("hello\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "feature commit")
            # Advance origin/main on a protected file AFTER branching
            git("checkout", "main")
            (repo / "data" / "protected.txt").write_text("v2 upstream\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-m", "upstream protected change")
            git("update-ref", "refs/remotes/origin/main", "HEAD")
            git("checkout", "feature")
            with mock.patch.object(audit, "ROOT", repo):
                changed = audit.protected_changes("origin/main")
            self.assertEqual(changed, [], "Upstream protected change after merge-base must not be flagged as branch change")

    # Comment #12: retina_cycle6/custody.py:207
    def test_12_custody_open_pinned_validates_pin_before_reading_bytes(self):
        read_called = False
        def spy_read_bytes(self):
            nonlocal read_called
            read_called = True
            return b"secret"
        with mock.patch.object(Path, "read_bytes", spy_read_bytes):
            with self.assertRaises(custody.Refused):
                custody.open_pinned("/tmp/neutral_cache.bin", "https://example.invalid/GSE281959_held.gz")
        self.assertFalse(read_called, "Path.read_bytes() must not be called before pin_of() validates the URL")

    # Comment #13: retina_cycle6/models.py:363
    def test_13_models_o06_excludes_array_scale_sensitivity_duplicates(self):
        rows, stability = models.profiles()
        self.assertEqual(len(rows), 15, f"Expected 15 O06 profile rows, got {len(rows)}")
        self.assertEqual(stability["rows"], 15)

    # Comment #14: retina_cycle6/novelty.py:58
    def test_14_novelty_summary_cache_name_is_deterministic_across_processes(self):
        code = "from retina_cycle6 import novelty; print(novelty.summary_cache_name(['35413909', '33847261']))"
        env1 = {**os.environ, "PYTHONHASHSEED": "1"}
        env2 = {**os.environ, "PYTHONHASHSEED": "2"}
        r1 = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env1)
        r2 = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env2)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(r1.stdout.strip(), r2.stdout.strip())

    # Comment #15: retina_cycle6/novelty.py:94
    def test_15_novelty_cache_binds_query_and_retrieval_date(self):
        k1 = novelty.query_cache_name("N01_pubmed_1", "query A", "2027-01-01")
        k2 = novelty.query_cache_name("N01_pubmed_1", "query B", "2027-01-01")
        k3 = novelty.query_cache_name("N01_pubmed_1", "query A", "2027-01-02")
        self.assertNotEqual(k1, k2, "Different query text must produce a different cache key")
        self.assertNotEqual(k1, k3, "Different retrieval date must produce a different cache key")

    # Comment #16: retina_cycle6/strategy.py:261
    def test_16_strategy_k1_c6_measure_states_gse200621_panel_dominant(self):
        rows = strategy.hypothesis_evidence()
        row = next(r for r in rows if r["hypothesis"] == "C6-MEASURE" and r["context"] == "K1")
        self.assertNotIn("in the two rd10 bulk contrasts", row["favourable"])
        self.assertIn("GSE200621", row["contrary"])
        self.assertIn("PANEL_DOMINANT", row["contrary"])
        self.assertEqual(row["direction_consistent"], 0)

    # Comment #17: retina_cycle6/strategy.py:344
    def test_17_strategy_m3_excludes_unmeasured_protein_axis_p(self):
        m3 = next(m for m in strategy.MEASURES if m[0] == "M3")
        self.assertNotIn("P", m3[2])
        rows, _ = strategy.measurement_priority()
        m3_row = next(r for r in rows if r["id"] == "M3")
        self.assertEqual(m3_row["pairs_separated"], 9)

    # Comment #18: retina_cycle6/strategy.py:352
    def test_18_strategy_m7_excludes_unmeasured_temporal_axis_t(self):
        m7 = next(m for m in strategy.MEASURES if m[0] == "M7")
        self.assertNotIn("T", m7[2])

    # Comment #19: retina_cycle6/strategy.py:392
    def test_19_strategy_tied_scores_receive_same_rank_and_joint_winners(self):
        rows, summary = strategy.measurement_priority()
        # Any two rows with the same score under separation_doubled must have the same position
        # Check M6 and M8 (both have 11 pairs_separated, access=0, independence=3, relative_cost=0 -> identical score)
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(
            by_id["M6"]["position_separation_doubled"],
            by_id["M8"]["position_separation_doubled"],
            "Tied measurements must share the exact same rank",
        )
        self.assertIn("first_place", summary)
        self.assertIsInstance(summary["first_place"]["separation doubled"], list)
        self.assertGreaterEqual(len(summary["first_place"]["separation doubled"]), 2)

    # Comment #20: retina_cycle6/explorer_template.html:145 & manuscript.py:118
    def test_20_explorer_template_and_manuscript_label_samples_not_animals(self):
        tpl = (ROOT / "retina_cycle6" / "explorer_template.html").read_text(encoding="utf-8")
        self.assertNotIn("n is animals per group", tpl)
        self.assertIn("samples per group", tpl)
        ms = (ROOT / "retina_cycle6" / "manuscript.py").read_text(encoding="utf-8")
        self.assertIn("sample columns", ms)


if __name__ == "__main__":
    unittest.main()
