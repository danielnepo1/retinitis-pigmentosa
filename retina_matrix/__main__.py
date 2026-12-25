"""Console and Matrix loyalty checks."""

import argparse
from retina_english import english
import json
from pathlib import Path
import sqlite3
import sys


def main():
    if sys.argv[1:2] == ["scientist"]:
        from .scientist.cli import main as scientist

        return scientist(sys.argv[2:])

    from . import release, validation

    parser = argparse.ArgumentParser(prog="python -m retina_matrix")
    sub = parser.add_subparsers(required=True, dest="cmd")
    sub.add_parser("scientist", help="Independent studies F1 of Matrix v4")
    for name in ["serve", "verify", "run"]:
        p = sub.add_parser(name)
        p.add_argument("--oct-zip", type=Path)
        p.add_argument("--originals", type=Path)
        p.add_argument("--erg-file", type=Path)
        if name == "serve":
            p.add_argument("--home", type=Path)
            p.add_argument("--port", type=int, default=3000)
            p.add_argument("--host", default="127.0.0.1")
            p.add_argument("--private-preview", action="store_true")
            p.add_argument("--external-worker", action="store_true")
        if name == "run":
            p.add_argument("key", choices=release.KEYS)
        if name == "verify":
            p.add_argument("--require-all", action="store_true")
    sub.add_parser("report").add_argument("key", choices=release.KEYS)
    sub.add_parser("commitment").add_argument("truth", type=Path)
    sub.add_parser("energy-series").add_argument("csv", type=Path)
    for name in ["freeze", "score", "review", "audit"]:
        p = sub.add_parser(name)
        p.add_argument("ledger", type=Path)
        if name == "freeze":
            p.add_argument("plan", type=Path)
        else:
            p.add_argument("id")
        if name == "score":
            p.add_argument("truth", type=Path)
        if name == "review":
            p.add_argument("stage", choices=["technical", "approve", "reject"])
            p.add_argument("--note", required=True)
    a = parser.parse_args()
    try:
        if a.cmd in ("serve", "run", "verify"):
            sources = release.Sources(a.oct_zip, a.originals, a.erg_file)
        if a.cmd == "serve":
            from .server import serve
            from retina_campaigns.store import Store, HOME

            return serve(
                Store(a.home or HOME), sources, a.host, a.port, a.external_worker, a.private_preview
            )
        elif a.cmd == "report":
            result = release.published(a.key)
        elif a.cmd == "verify":
            release.integrity()
            missing = [key for key in release.KEYS if not sources.available(key)]
            if a.require_all and missing:
                raise ValueError('Absent external sources of ' + ", ".join(missing))
            if sources.originals:
                release.Scans(sources)
            result = dict(
                edition="PASS",
                skipped=missing,
                recomputed=[release.reproduce(k, sources) for k in release.KEYS if k not in missing],
            )
        elif a.cmd == "run":
            result = release.compute(a.key, sources)
        elif a.cmd == "commitment":
            result = dict(target_hash=validation.target_digest(validation.parse(a.truth.read_bytes())))
        elif a.cmd == "energy-series":
            from .energy import evaluate_csv

            result = evaluate_csv(a.csv)
        elif a.cmd == "freeze":
            result = validation.freeze(a.ledger, validation.parse(a.plan.read_bytes()))
        elif a.cmd == "score":
            result = validation.score(a.ledger, a.id, a.truth)
        elif a.cmd == "review":
            result = validation.review(a.ledger, a.id, a.stage, a.note)
        elif a.cmd == "audit":
            result = validation.audit(a.ledger, a.id)
        print(json.dumps(english(result, schema=True), ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, OSError, TypeError, KeyError, ArithmeticError, sqlite3.Error) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
