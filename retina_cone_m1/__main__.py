"""Command line. verify | bench | screen | fetch | run. Research use only."""

import argparse
import json
from pathlib import Path
import sys

from . import DATA, PLAN, intake, lock
from .confirm import evaluate
from .model import Blocked


def main():
    parser = argparse.ArgumentParser(prog="retina_cone_m1", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify", help="check the lock and recompute the sealed benchmark")
    sub.add_parser("bench", help="print the sealed F1 benchmark")
    sub.add_parser("screen", help="read design metadata from GEO").add_argument("accession", nargs="+")
    fetch = sub.add_parser("fetch", help="download an admitted series outside the repository")
    fetch.add_argument("accession")
    fetch.add_argument("project", help="BioProject of the series, PRJNA...")
    fetch.add_argument("directory")
    run = sub.add_parser("run", help="apply the locked protocol to a cohort sheet")
    run.add_argument("sheet")
    run.add_argument("--post-hoc", action="store_true", help="allow an exposed cohort under a post hoc label")
    args = parser.parse_args()
    lock()
    try:
        if args.command in ("verify", "bench"):
            from . import bench

            out = json.loads(json.dumps(bench.record()))
            if args.command == "verify":
                same = bench.same(out, json.loads((DATA / "bench.json").read_bytes()))
                print(f"{PLAN['id']}: lock OK, sealed F1 benchmark {'reproduced' if same else 'DIFFERS'}")
                return 0 if same else 1
        elif args.command == "screen":
            out = [intake.screen(a) for a in args.accession]
        elif args.command == "fetch":
            out = intake.fetch(args.accession, args.project, args.directory)
        else:
            kind, sheet, libraries = intake.load(Path(args.sheet), args.post_hoc)
            out = dict(accession=sheet["accession"], analysis=kind, evidence="F2",
                       **evaluate(libraries, tuple(sheet["disease_genes"])))
    except Blocked as error:
        out = dict(protocol=PLAN["id"], status="BLOCKED", reasons=[str(error)])
    except OSError as error:
        out = dict(protocol=PLAN["id"], status="BLOCKED", reasons=["NETWORK_OR_FILE"], error=str(error))
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
