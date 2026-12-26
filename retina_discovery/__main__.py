"""Reproduce Discovery studies without network access or modification of any frozen artifact."""

import argparse
import json

from . import composition, heterogeneity, network, priorities, read, selectivity, single_cell
from retina_matrix.validation import check, digest
from .catalog import dossier, panel, replay
from .extract import extract
from .transfer import TRAIN, forecast


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("predict").add_argument("rd10")
    repeat = commands.add_parser("replay")
    repeat.add_argument("rd10")
    repeat.add_argument("p23h")
    commands.add_parser("propose").add_argument("edge")
    search = commands.add_parser("relations")
    search.add_argument("--node")
    search.add_argument("--question")
    for name in ("verify", "panel", "rank"):
        commands.add_parser(name)
    commands.add_parser("screen").add_argument("study", choices=["D02"])
    commands.add_parser("sensitivity").add_argument("study", choices=["D03"])
    extra = commands.add_parser("explore")
    extra.add_argument("study", choices=["D01-E1"])
    extra.add_argument("--rd10", required=True)
    extra.add_argument("--p23h", required=True)
    for name in ("inspect", "analyze"):
        cells = commands.add_parser(name)
        cells.add_argument("study", choices=["D03"] if name == "inspect" else ["D03", "D03-E1"])
        cells.add_argument("--input", required=True, help="GSE183206 aggregate HDF5 outside Git")
        cells.add_argument("--metadata", help="GEO series matrix gzip (default alongside HDF5)")
    args = parser.parse_args()
    if args.command == "predict":
        out = forecast(extract(TRAIN, args.rd10))
    elif args.command == "replay":
        out = replay(args.rd10, args.p23h)
    elif args.command == "explore":
        out = heterogeneity.run(args.rd10, args.p23h)
        check(digest(out) == digest(read("heterogeneity")), "D01-E1 replay mismatch")
    elif args.command == "screen":
        out = composition.screen()
    elif args.command == "sensitivity":
        data = dossier()
        out = dict(study="D03", scope="stored exploratory aggregates",
                   checks=data["single_cell"]["sensitivity"], post_hoc=data["selectivity"])
    elif args.command in ("inspect", "analyze"):
        data = single_cell.load(args.input, args.metadata)
        if args.command == "inspect":
            out = dict(source=single_cell.sources(), shape=single_cell.SIZE,
                       flow=single_cell.select(data, "primary")[1])
        else:
            out = single_cell.analyze(data)
            single_cell.verify(out)
            check(digest(out) == digest(read("d03_result")), "D03 replay mismatch")
            if args.study == "D03-E1":
                out = selectivity.run(data, out)
                check(digest(out) == digest(read("selectivity")), "D03-E1 replay mismatch")
    elif args.command == "relations":
        out = network.query(network.build(), node=args.node, question=args.question)
    elif args.command == "propose":
        out = priorities.propose(args.edge)
    elif args.command == "rank":
        out = priorities.rank()
    elif args.command == "panel":
        out = panel()
    else:
        from retina_matrix.release import integrity
        integrity()
        data = panel()
        result = data["result"]
        out = dict(status="PASS", scope="aggregate only", study=result["study"], verdict=result["verdict"],
                   topics=len(data["network"]["nodes"]), conflicts=data["network"]["conflicts"],
                   history=len(data["history"]), follow_ups=len(data["priorities"]),
                   D02=data["composition"]["gate"], D03=data["studies"]["D03"]["status"],
                   cone_checks_complete=data["single_cell"]["sensitivity"]["cone"]["complete"])
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
