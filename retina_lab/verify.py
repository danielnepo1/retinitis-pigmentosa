"""Reprodução em armazenamento descartável. Nunca atualiza a referência."""

import json
import math
import tempfile

from retina_lab import ROOT, VERSION
from retina_lab.analysis.planner import rank
from retina_lab.core.experiment import template
from retina_lab.core.identity import BASE, digest, encode, environment, hashes
from retina_lab.core.scheduler import replay, run
from retina_lab.evidence.registry import analyze


def report():
    record = dict(engine=VERSION, base=BASE, environment=environment(), planner=rank(), experiments={})
    with tempfile.TemporaryDirectory() as folder:
        for k in "ABC":
            item = analyze(k)
            job = run(template(k), folder)
            uid = job["manifest"]["id"]
            replay(uid, folder)
            record["experiments"][k] = {
                "reanalysis": dict(
                    summary=item["summary"],
                    metrics=item["metrics"],
                    limitations=item["limitations"],
                    reader=item["reader"],
                    sha256=digest(encode(item)),
                ),
                "synthetic": dict(
                    id=uid,
                    sha256=job["sha256"],
                    events=len(job["events"]),
                    readings=len(job["readings"]),
                    decision=job["analysis"]["decision"],
                    contrasts=job["analysis"]["contrasts"],
                ),
            }
    return record


def match(actual, expected):
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            match(actual[k], v) for k, v in expected.items()
        )
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(match(a, b) for a, b in zip(actual, expected))
    if isinstance(expected, float):
        return math.isclose(actual, expected, rel_tol=0, abs_tol=1e-10)
    return actual == expected


def main():
    pinned = json.loads((ROOT / "manifests/lab/release.json").read_bytes())
    if hashes(pinned) != pinned:
        raise ValueError("Arquivos divergentes da distribuição")
    expected = json.loads((ROOT / "resultados/lab/reference.json").read_bytes())
    current = report()
    same = expected["environment"] == current["environment"]
    if not same:
        # Entre ambientes, comparar somente as métricas e decisões publicadas.
        for row in (expected, current):
            del row["environment"]
            for data in row["experiments"].values():
                del data["synthetic"]["id"], data["synthetic"]["sha256"], data["reanalysis"]["sha256"]
    equivalent = encode(current) == encode(expected) if same else match(current, expected)
    if not equivalent:
        raise ValueError("Reprodução divergente")
    print("PASS · A/B/C ·", "hashes idênticos" if same else "resumos equivalentes (atol 1e-10)")


if __name__ == "__main__":
    main()
