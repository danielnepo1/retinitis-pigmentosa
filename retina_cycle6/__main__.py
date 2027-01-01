"""python -m retina_cycle6 <command>. Offline unless a folder of pinned inputs is given."""

import argparse
import json
import sys

from . import ID, audit, custody


def main(argv=None):
    parser = argparse.ArgumentParser(prog="retina_cycle6", description=f"{ID}: audit, robustness and identifiability. F1 and F2 only.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify", help="offline checks: inventories, custody, protected folders, recorded tallies")
    sub.add_parser("inventory", help="write the sha256 inventory of Cycle 6")
    fetch = sub.add_parser("fetch", help="fetch the pinned tables of already exposed analyses into a folder outside the repository")
    fetch.add_argument("folder")
    run = sub.add_parser("audit", help="run C6-AUDIT/1, C6-INFLUENCE/1 and C6-REFIT/1 part A on a folder of pinned inputs")
    run.add_argument("--inputs", required=True)
    run.add_argument("--matrix", help="the pinned single-cell matrix of GSE183206, for the guarded replay of C5-WITHIN/1")
    args = parser.parse_args(argv)
    if args.command == "verify":
        out = audit.verify()
    elif args.command == "inventory":
        out = dict(files=audit.write_inventory())
    elif args.command == "fetch":
        reg, done = custody.register(), []
        for entry in reg["entries"]:
            if entry["cls"] in custody.EXPOSED_CLASSES:
                for pin in entry["pins"]:
                    done.append(str(custody.fetch(pin["url"], f"{args.folder}/{entry['id']}", reg)))
        out = dict(fetched=len(done))
    else:
        out = audit.run(args.inputs, args.matrix)
    print(json.dumps(out, indent=1, default=str))
    return 0 if out.get("status", "PASS") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
