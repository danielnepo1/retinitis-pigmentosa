"""Lab command line interface."""

import argparse
from retina_english import english
import json
from pathlib import Path

from retina_lab.analysis.planner import rank
from retina_lab.core import scheduler as s
from retina_lab.core.experiment import load, template
from retina_lab.evidence.registry import ADAPTERS, analyze, index, CATALOG


def main():
    parser = argparse.ArgumentParser(prog="python -m retina_lab")
    commands = parser.add_subparsers(required=True, dest="cmd")
    run = commands.add_parser("run")
    run.add_argument("protocol", help="A, B, C or JSON/YAML path")
    run.add_argument("--until", type=int, default=4)
    run.add_argument("--seed", type=int)
    run.add_argument("--strength", type=float)
    run.add_argument("--replicas", type=int)
    run.add_argument("--mechanism")
    commands.add_parser("reanalyze").add_argument("key", choices=ADAPTERS)
    for name in ("catalog", "history", "plan", "index", "verify"):
        commands.add_parser(name)
    for name in ("replay", "resume", "compare", "export"):
        cmd = commands.add_parser(name)
        cmd.add_argument("uid")
        if name == "compare":
            cmd.add_argument("other")
        if name == "export":
            cmd.add_argument("target", type=Path)
    web = commands.add_parser("serve")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=3000)
    a = parser.parse_args()
    try:
        if a.cmd == "verify":
            from retina_lab.verify import main as verify_release

            return verify_release()
        if a.cmd == "serve":
            from retina_lab.server import serve

            return serve(a.host, a.port)
        if a.cmd == "run":
            p = template(a.protocol) if a.protocol in ADAPTERS else load(a.protocol)
            for field, obj in [
                ("replicas", p["resource_budget"]),
                ("seed", p),
                ("strength", p["intervention_or_parameter_change"]),
                ("mechanism", p),
            ]:
                if getattr(a, field) is not None:
                    obj[field] = getattr(a, field)
            job = s.run(p, until=a.until)
        elif a.cmd == "resume":
            old = s.read(a.uid)
            if s.freeze(old["manifest"]["protocol"]) != old["manifest"]:
                raise ValueError("Environment or divergent protocol")
            job = s.run(old["manifest"]["protocol"])
        elif a.cmd == "replay":
            job = s.replay(a.uid)
        else:
            if a.cmd == "export":
                package = s.package(a.uid)
                with a.target.open("xb") as f:
                    f.write(package)
                print(a.target)
                return
            result = {
                "plan": rank,
                "history": s.history,
                "index": index,
                "catalog": lambda: [i.capabilities() for i in CATALOG.values()],
                "reanalyze": lambda: analyze(a.key),
                "compare": lambda: s.compare(s.read(a.uid), s.read(a.other)),
            }[a.cmd]()
            print(json.dumps(english(result, schema=True), indent=2, ensure_ascii=False, allow_nan=False))
            return
        print(
            json.dumps(
                dict(
                    id=job["manifest"]["id"],
                    sha256=job["sha256"],
                    completed=job["completed"],
                    mode="SYNTHETIC",
                    analysis=english(job.get("analysis"), schema=True),
                ),
                indent=2,
                sort_keys=True,
                ensure_ascii=False,
            )
        )
    except (ValueError, OSError, ArithmeticError, TypeError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
