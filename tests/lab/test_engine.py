from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from retina_lab.analysis.planner import rank
from retina_lab.core import scheduler as s
from retina_lab.core.experiment import load, template, validate
from retina_lab.core.identity import stream
from retina_lab.evidence.registry import analyze, CATALOG, index


class Engine(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)

    def test_resume_replay(self):
        for k in "ABC":
            p = template(k)
            job = s.run(p, self.path, 2)
            self.assertNotIn("analysis", job)
            self.assertTrue(all(r["time"] <= 2 for r in job["readings"]))
            self.assertEqual(3, len(job["events"]))
            uid = job["manifest"]["id"]
            full = s.run(p, self.path)
            self.assertEqual(full, s.run(p, self.path / "clean"))
            self.assertEqual(full, s.replay(uid, self.path))
            self.assertEqual(1, sum("ativação após basal" in e["operations"] for e in full["events"]))
            self.assertEqual(5 * len(p["instrument_ids"]), full["clock"])
            self.assertEqual(
                len(full["readings"]),
                len({(x["time"], x["group"], x["replica"], x["instrument"]) for x in full["readings"]}),
            )
            with ZipFile(BytesIO(s.package(uid, self.path))) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(p, json.loads(z.read("protocol.json")))
                self.assertEqual(full["manifest"], json.loads(z.read("manifest.json")))
                self.assertFalse(any("fase5" in f for f in z.namelist()))

    def test_schedule_and_addressing(self):
        p = template("A")
        a = s.run(p, self.path)
        p["observation_schedule"] = [0, 2, 4]
        self.assertEqual(0, s.run(p, self.path, 1)["events"][-1]["time"])
        b = s.run(p, self.path)
        self.assertNotEqual(a["manifest"]["id"], b["manifest"]["id"])
        self.assertEqual(a["analysis"]["contrasts"], b["analysis"]["contrasts"])
        self.assertEqual(3, len(b["events"]))
        self.assertEqual(
            4,
            len(
                {
                    stream(21, k, i, j).random()
                    for k, i, j in [("A", 1, "x"), ("B", 1, "x"), ("B", 1, "y"), ("B", 2, "y")]
                }
            ),
        )

    def test_cache_and_concurrency(self):
        with ThreadPoolExecutor(3) as pool:
            jobs = list(pool.map(lambda _: s.run(template("A"), self.path), range(3)))
        self.assertTrue(jobs[0] == jobs[1] == jobs[2])
        self.assertEqual(len(s.history(self.path)), 1)
        path = next(self.path.glob("*.json"))
        job = jobs[0]
        job["readings"][0]["value"] = 17
        path.write_text(json.dumps(job))
        with self.assertRaises(ValueError):
            s.run(template("A"), self.path)

    def test_no_future_readout_or_stale_code(self):
        p = template("C")
        job = s.run(p, self.path)
        with self.assertRaisesRegex(ValueError, "already exceeded"):
            s.run(p, self.path, until=0)
        with patch("retina_lab.core.identity.LOADED", {}):
            with self.assertRaisesRegex(ValueError, "Restart"):
                s.freeze(p)
            with self.assertRaisesRegex(ValueError, "Restart"):
                analyze("C")
        self.assertEqual(job, s.read(job["manifest"]["id"], self.path))

    def test_controls_and_unknowns(self):
        for field, value in (
            ("controls", []),
            ("calibration_data", None),
            ("primary_endpoint", "Light"),
            ("unit", "h"),
            ("time_unit", "h"),
            ("units", {"abundancia": "u.a."}),
            ("seed", False),
            ("seed", -1),
            ("model_id", "Chen"),
            ("instrument_ids", ["chen"]),
            ("solver_config", {}),
            ("extra", 1),
            ("observation_schedule", [0, 4, 2]),
            ("observation_schedule", [0, 0, 4]),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(template("A") | {field: value})
        for bad in (float("nan"), -0.2, 0.501, True, ".4"):
            p = template("C")
            p["intervention_or_parameter_change"]["strength"] = bad
            with self.assertRaises(ValueError):
                validate(p)
        p = template("B")
        p["initial_state"]["C"] = 0
        self.assertEqual(s.freeze(template("B")), s.freeze(p))
        p["initial_state"]["C"] = False
        with self.assertRaises(ValueError):
            validate(p)

    def test_files(self):
        p = template("A")
        file = self.path / "a.json"
        file.write_text(json.dumps(p))
        self.assertEqual(p, load(file))
        try:
            import yaml
        except ImportError:
            return
        file = file.with_suffix(".yaml")
        file.write_text(yaml.safe_dump(p))
        self.assertEqual(p, load(file))

    def test_competitors_and_comparison(self):
        a = s.run(template("A"), self.path)
        c = s.run(template("C"), self.path)
        with self.assertRaises(ValueError):
            s.compare(a, c)
        p = template("A")
        p["intervention_or_parameter_change"]["strength"] = 0
        control = s.run(p, self.path)
        contrast = s.compare(control, a)["difference"]
        self.assertAlmostEqual(0.35, contrast["trafego"])
        self.assertEqual(0, contrast["sinal"])
        self.assertEqual(0, contrast["abundancia"])
        x, y = c["states"]["0:cenario"], c["states"]["0:rival"]
        self.assertGreater(y["novas"], x["novas"])
        for field in ("marcador", "integracao", "funcao", "assistida"):
            self.assertEqual(x[field], y[field])
        self.assertEqual(8, c["analysis"]["contrasts"]["marcador"]["n"])

    def test_budget_and_boundaries(self):
        for k in "ABC":
            p = template(k)
            p["resource_budget"]["replicas"] = 32
            p["intervention_or_parameter_change"]["strength"] = 1 if k == "B" else 0.5
            j = s.run(p, self.path)
            self.assertLessEqual(len(j["readings"]), 1024)
            p["resource_budget"]["replicas"] += 1
            with self.assertRaises(ValueError):
                validate(p)
        for m in range(5):
            j = s.run(template("B") | {"mechanism": f"M{m}"}, self.path)
            if m < 2:
                self.assertEqual(
                    {"ausente"}, {r["qc"] for r in j["readings"] if r["instrument"] == "nad"}
                )

    def test_observation(self):
        inst = CATALOG["surface"]
        for x, status in [
            (0, "zero"),
            (0.0004, "zero"),
            (0.005, "abaixo_ld"),
            (1.02, "saturado"),
            (0.5, "ok"),
        ]:
            self.assertEqual(status, inst.quality_control(x))

        def read(x, failure=False, seed=1):
            return inst.execute(x, stream(seed, "A"), inst.calibrate(), failure)

        self.assertEqual("falha", read({}, True)["qc"])
        self.assertEqual("ausente", read({"sinal": 0.2})["qc"])
        self.assertNotEqual(0.5, read({"trafego": 0.5})["value"])
        zero = read({"trafego": 0.0}, seed=4)
        below = read({"trafego": 0.0}, seed=0)
        self.assertEqual(("zero", 0), (zero["qc"], zero["value"]))
        self.assertEqual(("abaixo_ld", None), (below["qc"], below["value"]))
        with self.assertRaises(ValueError):
            CATALOG["chen"].execute({}, None, None)
        with self.assertRaises(ValueError):
            inst.validate_setup("trafego", "u.a.", 129)
        with self.assertRaises(ValueError):
            inst.calibrate(1, 1)

    def test_catalog_stations(self):
        stations = {item.station for item in CATALOG.values()}
        self.assertEqual(
            {
                "Cultura e organoides",
                "Preparação de amostras",
                "Proteínas",
                "Microscopia",
                "Metabolismo",
                "Genômica e RNA",
                "Eletrofisiologia",
                "Imagem retiniana",
                "Visão funcional",
                "Computação científica",
            },
            stations,
        )
        compute = CATALOG["compute"]
        self.assertEqual(("Computação científica", "BLOQUEADO"), (compute.station, compute.status))
        self.assertFalse(compute.capabilities()["operational"])

    def test_ledger(self):
        self.assertEqual(10, len(index()["hipoteses"]))
        self.assertEqual(70, len(index()["registro"]))
        self.assertEqual(96, len(index()["atlas"]))
        self.assertEqual("BLOQUEADO", rank()[0]["status"])
        self.assertEqual(9, analyze("A")["metrics"][0]["value"])
        for k in "ABC":
            self.assertEqual("REANÁLISE", analyze(k)["mode"])
            self.assertTrue(analyze(k)["limitations"])
