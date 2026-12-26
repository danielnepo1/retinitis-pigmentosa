"""Reproduce D01 without network access or modification of any frozen artifact."""

import argparse
import json

from . import network, priorities
from .catalog import panel, replay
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
    args = parser.parse_args()
    if args.command == "predict":
        out = forecast(extract(TRAIN, args.rd10))
    elif args.command == "replay":
        out = replay(args.rd10, args.p23h)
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
                   history=len(data["history"]), follow_ups=len(data["priorities"]))
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
