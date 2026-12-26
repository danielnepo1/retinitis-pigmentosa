"""Reprodução em armazenamento descartável. Nunca atualiza a referência."""

import math
import tempfile

from retina_lab import VERSION
from retina_lab.analysis.planner import rank
from retina_lab.core.experiment import template
from retina_lab.core.identity import BASE, digest, encode, environment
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
    from retina_discovery.lab_release import verify

    verify()


if __name__ == "__main__":
    main()
