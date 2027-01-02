"""python -m retina_cycle6 <command>. Offline unless a command says it uses the network. Nothing is installed globally."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from . import DATA, ID, ROOT, audit, custody

STEPS = {  # product -> the step that makes it
    "O01": "panels", "O02": "panels", "O03": "atlas", "O05": "atlas", "O04": "simulate", "O06": "simulate", "O07": "simulate",
    "O08": "prioritize", "O09": "prioritize", "O10": "search",
}
PROFILES = {
    "offline-minimal": ("simulate-check", "atlas", "products", "report", "explorer", "verify"),
    "audit": ("audit", "panels", "atlas", "products", "report", "explorer", "verify"),
    "public": ("search", "prioritize", "products", "report", "explorer", "verify"),
}


def _digest():
    files = [p for folder in (DATA, ROOT / "docs" / "cycle6") for p in sorted(folder.rglob("*")) if p.is_file() and p.name != "cycle6.sha256"]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def step(name, args):
    """Run one step. A missing input is reported as BLOCKED with the argument that would unblock it."""
    from . import atlas, explorer, models, novelty, panels, products, report, signals, strategy
    def need():
        if not args.inputs:
            raise FileNotFoundError("--inputs <folder of pinned inputs> was not given (python -m retina_cycle6 fetch <folder>)")
        folder = Path(args.inputs).resolve()
        if folder == ROOT or ROOT in folder.parents:
            raise FileNotFoundError("--inputs must be a folder outside the repository: external inputs are never read from, or written into, the protected tree")
        return str(folder)
    if name == "audit":
        folder = need()
        matrix = args.matrix
        if not matrix:
            default_matrix = Path(folder) / "GSE183206" / "GSE183206_aggr_filtered_counts_matrix.h5"
            if not default_matrix.is_file():
                raise FileNotFoundError(
                    f"pinned matrix not found at {default_matrix}; supply --matrix <path> or run fetch into --inputs"
                )
            matrix = str(default_matrix)
        return audit.run(folder, matrix)
    if name == "panels":
        folder = need()
        return dict(panel=panels.panel(folder)["verdict"], signals=signals.signals(folder)["verdict"])
    if name == "atlas":
        return dict(expectation_held=atlas.run()["expectation_of_the_plan"]["held"])
    if name == "simulate":
        return dict(state=models.run(args.limit)["state"])
    if name == "simulate-check":  # F1, in memory: nothing stored is rewritten
        means = models.mixture()["means"]
        return dict(mixture=[means["sample_1"], means["sample_2"], means["difference"], means["relative_fall_per_cent"]], d02_templates=len(models.d02()["templates"]), pairs=len(models.pairs()))
    if name == "prioritize":
        return dict(state=strategy.run(need(), args.date, offline=args.offline)["state"])
    if name == "search":
        novelty.search(args.date, offline=args.offline)
        rows = novelty.matrix()
        return dict(matrix_rows=len(rows) if hasattr(rows, "__len__") else "written")
    if name == "products":
        return products.write()
    if name == "report":
        written = report.write()
        return dict(pages=len(written) if hasattr(written, "__len__") else "written")
    if name == "explorer":
        return explorer.build()
    if name == "verify":
        return audit.verify()
    raise ValueError(name)


def coordinate(args):
    wanted = [p.strip().upper() for p in args.products.split(",")] if args.products else None
    if wanted:
        unknown = [p for p in wanted if p not in STEPS]
        if unknown:
            return dict(status="FAIL", error=f"unknown product: {', '.join(unknown)}; choose from {', '.join(sorted(STEPS))}")
        steps = list(dict.fromkeys(STEPS[p] for p in wanted)) + ["products", "report", "explorer", "verify"]
    else:
        steps = list(PROFILES[args.profile])
    if args.offline and not wanted:
        steps = [s for s in steps if s not in ("search",) or args.profile == "public"]
    before, modules = _digest(), {}
    for name in steps:
        try:
            out = step(name, args)
            modules[name] = dict(status="PASS" if out.get("status", "PASS") == "PASS" else "FAIL", detail=out if name != "verify" else {"checks": len(out.get("checks", []))})
        except FileNotFoundError as error:
            modules[name] = dict(status="BLOCKED", detail=str(error))
        except ConnectionError as error:
            modules[name] = dict(status="BLOCKED_BY_NETWORK", detail=str(error))
    after = _digest()
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    bad = [k for k, v in modules.items() if v["status"] == "FAIL"]
    blocked = [k for k, v in modules.items() if v["status"] in ("BLOCKED", "BLOCKED_BY_NETWORK")]
    status = "FAIL" if bad else "BLOCKED" if blocked else "PASS"
    return dict(status=status, profile=None if wanted else args.profile, products=wanted or "all of the profile", offline=args.offline, modules=modules,
                files_changed_by_this_run=changed,
                note="A deterministic step leaves the stored files byte for byte as they were. A BLOCKED step names the argument that would unblock it.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="retina_cycle6", description=f"{ID}: audit, robustness and identifiability. F1 and F2 only. Research use; no clinical guidance.")
    sub = parser.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--inputs", help="folder of pinned inputs outside the repository (made by the fetch command)")
    common.add_argument("--matrix", help="the pinned single-cell matrix of GSE183206, for the guarded replay of C5-WITHIN/1")
    common.add_argument("--offline", action="store_true", help="never open the network; read the cache under RETINA_C6_WORK")
    common.add_argument("--date", default="2027-01-01", help="the date written into a search record")
    common.add_argument("--limit", type=int, default=None, help="replicates per cell of the benchmark; omit for the registered design")
    sub.add_parser("verify", help="offline checks: inventories, custody, protected folders, recorded tallies")
    sub.add_parser("inventory", help="write the sha256 inventory of Cycle 6")
    fetch = sub.add_parser("fetch", help="NETWORK: fetch the pinned tables of already exposed analyses into a folder outside the repository")
    fetch.add_argument("folder")
    helps = dict(audit="C6-AUDIT/1, C6-INFLUENCE/1 and C6-REFIT/1 part A on the pinned inputs", panels="C6-PANEL/1 and C6-SIGNALS/1 (O01, O02) on the pinned inputs",
                 atlas="C6-ATLAS/1: atlas, order of events (O03), recovery windows (O05); offline", simulate="C6-MODELS/1: benchmark, pairs, profiles (O04, O06, O07); F1, offline",
                 prioritize="C6-STRATEGY/1: screen audit, contracts, O08, O09; NETWORK unless --offline", search="C6-NOVELTY/1 (O10): NETWORK unless --offline",
                 report="render the pages of docs/cycle6, the products file and the Explorer data", products="write cycle6_products.json and the coverage table",
                 explorer="build the local Cone State Explorer from the verified tables")
    for name, text in helps.items():
        sub.add_parser(name, help=text, parents=[common])
    run = sub.add_parser("run", help="coordinated run by profile or by product", parents=[common])
    run.add_argument("--profile", choices=sorted(PROFILES), default="offline-minimal", help="offline-minimal (default, no network, no inputs), audit (needs --inputs), public (network)")
    run.add_argument("--products", help="comma-separated products, for instance O03,O05; dependencies are resolved")
    args = parser.parse_args(argv)
    if args.command == "inventory":
        out = dict(files=audit.write_inventory())
    elif args.command == "fetch":
        reg, done = custody.register(), []
        for entry in reg["entries"]:
            if entry["cls"] in custody.EXPOSED_CLASSES:
                for pin in entry["pins"]:
                    done.append(str(custody.fetch(pin["url"], f"{args.folder}/{entry['id']}", reg)))
        out = dict(fetched=len(done))
    elif args.command == "run":
        out = coordinate(args)
    elif args.command == "report":
        out = dict(products=step("products", args), report=step("report", args), explorer=step("explorer", args))
    else:
        try:
            out = step(args.command, args)
        except FileNotFoundError as error:
            out = dict(status="BLOCKED", module=args.command, detail=str(error))
        except ConnectionError as error:
            out = dict(status="BLOCKED_BY_NETWORK", module=args.command, detail=str(error))
    print(json.dumps(out, indent=1, default=str, sort_keys=True))
    return 0 if out.get("status", "PASS") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
