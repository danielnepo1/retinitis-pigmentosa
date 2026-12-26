"""Reprodução em armazenamento descartável. Nunca atualiza a referência."""

import json
import math
import tempfile
from zipfile import ZipFile

from retina_lab import ROOT, VERSION
from retina_lab.analysis.planner import rank
from retina_lab.core.experiment import template
from retina_lab.core.identity import BASE, digest, encode, environment, hashes, source_hashes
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


def portuguese_lab_sources():
    archive = ROOT / "archive/pt-9dd0de9.zip"
    with ZipFile(archive) as sealed:
        return {
            name: digest(sealed.read(name))
            for name in sealed.namelist()
            if name.startswith("retina_lab/") and name.endswith(".py")
        }


def same_code_edition():
    return source_hashes() == portuguese_lab_sources()


def strip_environment_hashes(record):
    del record["environment"]
    for data in record["experiments"].values():
        del data["synthetic"]["id"], data["synthetic"]["sha256"], data["reanalysis"]["sha256"]


def main():
    pinned = json.loads((ROOT / "manifests/lab/release.json").read_bytes())
    if hashes(pinned) != pinned:
        raise ValueError("Distinguished distribution files")
    expected = json.loads((ROOT / "results/lab/reference.json").read_bytes())
    current = report()
    same_environment = expected["environment"] == current["environment"]
    same_edition = same_code_edition()
    strict = same_environment and same_edition
    if not strict:
        # Hash identity includes environment and retina_lab sources. Keep the
        # published summaries when either the runtime or the code edition differs.
        for row in (expected, current):
            strip_environment_hashes(row)
    equivalent = encode(current) == encode(expected) if strict else match(current, expected)
    if not equivalent:
        raise ValueError("Diversifying reproduction")
    if strict:
        status = "identical hashes"
    elif not same_edition:
        status = "code edition differs from the Portuguese reference; equivalent summaries (atol 1e-10)"
    else:
        status = "equivalent summaries (atol 1e-10)"
    print("PASS · A/B/C ·", status)


if __name__ == "__main__":
    main()
