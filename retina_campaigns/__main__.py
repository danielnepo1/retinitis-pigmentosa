"""CLI for local search and continuous server."""

import argparse
from retina_english import english
import json
from pathlib import Path
from zipfile import BadZipFile

from .archive import package, verify
from .design import MISSIONS, POLICIES
from .evidence import assess, library
from .research import compare
from .store import HOME, Store
from .worker import loop


def main():
    parser = argparse.ArgumentParser(prog="python -m retina_campaigns")
    parser.add_argument("--home", type=Path, default=HOME)
    cmd = parser.add_subparsers(dest="cmd", required=True)
    serve = cmd.add_parser("serve")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=3000)
    serve.add_argument("--external-worker", action="store_true")
    serve.add_argument("--private-preview", action="store_true")
    worker = cmd.add_parser("worker")
    worker.add_argument("--once", action="store_true", help="Clear queue and close")
    worker.add_argument("--parent", type=int, help=argparse.SUPPRESS)
    cmd.add_parser("list")
    cmd.add_parser("cancel-series").add_argument("id")
    for name in ("create", "run", "series"):
        c = cmd.add_parser(name)
        if name == "series":
            c.add_argument("--cycles", type=int, required=True)
            c.add_argument("--hours", type=int, default=0)
        c.add_argument("mission", choices=MISSIONS)
        c.add_argument("--policy", choices=POLICIES, default="adaptive")
        for key in ("limit", "seed", "replicas", "cpu", "memory-mb", "disk-mb"):
            c.add_argument("--" + key, type=int)
    for name in ("pause", "resume", "cancel", "show", "replay", "export", "review"):
        c = cmd.add_parser(name)
        c.add_argument("id")
        if name == "export":
            c.add_argument("file", type=Path)
        if name == "review":
            c.add_argument("proposal")
            c.add_argument("stage", choices=["technical", "approved", "rejected"])
            c.add_argument("--actor", required=True)
            c.add_argument("--note", required=True)
    cmd.add_parser("compare").add_argument("ids", nargs="+")
    cmd.add_parser("verify").add_argument("file", type=Path)
    cmd.add_parser("backup").add_argument("file", type=Path)
    cmd.add_parser("evidence").add_argument("mission", choices=MISSIONS)
    cmd.add_parser("library").add_argument("query", nargs="?", default="")
    a = parser.parse_args()
    s = Store(a.home)
    try:
        if a.cmd == "serve":
            from .server import serve

            return serve(s, a.host, a.port, a.external_worker, a.private_preview)
        if a.cmd == "worker":
            return loop(s, a.once, a.parent)
        if a.cmd == "cancel-series":
            result = dict(cancelled=s.cancel_series(a.id))
        elif a.cmd in ("create", "run", "series"):
            uid = s.create(
                {
                    k: v
                    for k, v in vars(a).items()
                    if k not in ("home", "cmd", "cycles", "hours") and v is not None
                },
                cycles=getattr(a, "cycles", 1),
                hours=getattr(a, "hours", 0),
            )
            if a.cmd == "run":
                loop(s, once=True)
            c = s.get(uid)
            result = {k: c[k] for k in ("id", "state", "count", "checksum", "reason")}
        elif a.cmd == "list":
            result = s.listing()
        elif a.cmd == "show":
            result = s.get(a.id)
        elif a.cmd == "library":
            result = library(a.query)
        elif a.cmd == "evidence":
            result = assess(a.mission)
        elif a.cmd == "verify":
            result = verify(a.file)
        elif a.cmd == "replay":
            result = dict(id=s.create(s.get(a.id)["plan"], parent=a.id))
        elif a.cmd == "backup":
            s.backup(a.file)
            result = dict(file=str(a.file))
        elif a.cmd == "export":
            data = package(s, a.id)
            with a.file.open("xb") as f:
                f.write(data)
            result = dict(file=str(a.file))
        elif a.cmd == "compare":
            result = compare([s.get(i) for i in a.ids])
        elif a.cmd == "review":
            s.review(a.id, a.proposal, a.stage, a.actor, a.note)
            result = s.get(a.id)["reviews"]
        else:
            s.command(a.id, a.cmd)
            result = dict(state=s.get(a.id)["state"])
        print(json.dumps(english(result, schema=True), ensure_ascii=False, indent=2, allow_nan=False))
        if a.cmd == "run" and result["state"] != "done":
            parser.exit(1)
    except (ValueError, TypeError, KeyError, OSError, BadZipFile) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
